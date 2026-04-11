# src/hci_service.py
import asyncio
import uuid
import time
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel, Field, validator
from typing import Literal, Dict, Any, List, Optional

from .aa_core import evaluate_autonomy

app = FastAPI(title="HSARN Human‑Command Interface")

# ----------------------------------------------------------------------
# In‑memory store for pending proposals
# ----------------------------------------------------------------------
class ProposalInfo(BaseModel):
    proposal_id: str
    payload: Dict[str, Any]       # the JSON returned by evaluate_autonomy()
    created_at: float              # epoch seconds
    deadline: float                # epoch seconds (created_at + deadline_ms/1000)
    operator_id: Optional[str] = None
    response: Optional[Literal["APPROVE", "REJECT", "CANCEL"]] = None
    notes: Optional[str] = None
    request_extra: bool = False

# Mapping proposal_id → ProposalInfo
PROPOSALS: Dict[str, ProposalInfo] = {}

# ----------------------------------------------------------------------
# Request / Response models (used by UI)
# ----------------------------------------------------------------------
class EvaluateRequest(BaseModel):
    disaster: str
    catalogue_path: str = Field(..., description="Path to JSON/YAML catalogue")
    risk: Optional[float] = None
    confidence: Optional[float] = None
    model_path: Optional[str] = None
    input_json: Optional[str] = None
    device: str = "cpu"

    @validator("risk", "confidence")
    def _range_0_1(cls, v, field):
        if v is not None and not (0 <= v <= 1):
            raise ValueError(f"{field.name} must be in [0,1]")
        return v


class ResponseRequest(BaseModel):
    proposal_id: str
    response: Literal["APPROVE", "REJECT", "CANCEL"]
    operator_id: str
    request_extra: bool = False
    notes: Optional[str] = None


class EmergencyRequest(BaseModel):
    operator_id: str


# ----------------------------------------------------------------------
# Endpoints
# ----------------------------------------------------------------------
@app.post("/evaluate")
async def evaluate(req: EvaluateRequest):
    """
    Run the Adjustable‑Autonomy engine and create a new PROPOSE entry.
    The returned payload is also stored in the in‑memory proposal table.
    """
    result = evaluate_autonomy(
        disaster=req.disaster,
        catalogue_path=req.catalogue_path,
        risk=req.risk,
        confidence=req.confidence,
        model_path=req.model_path,
        input_json=req.input_json,
        device=req.device,
    )

    # --------------------------------------------------------------
    # Wrap the engine output into a PROPOSE *decision* that the UI will
    # display.  The UI expects the fields that the original Kafka
    # message carried.
    # --------------------------------------------------------------
    proposal_id = str(uuid.uuid4())
    now = time.time()
    deadline_ms = 120_000          # default – could be made configurable
    deadline = now + deadline_ms / 1000.0

    # Build a *decision* dict that mimics the former Kafka message
    decision = {
        "actionId": proposal_id,
        "type": "EVALUATE",
        "targetNode": "N/A",
        "risk": result["inputs"]["risk"],
        "confidence": result["inputs"]["confidence"],
        "decision": "PROPOSE",
        "justification": [
            f"Risk={result['inputs']['risk']:.3f}",
            f"Confidence={result['inputs']['confidence']:.3f}",
        ],
        "deadlineMs": deadline_ms,
        "policy": "default",
    }

    # Store the proposal so that later /response can look it up
    PROPOSALS[proposal_id] = ProposalInfo(
        proposal_id=proposal_id,
        payload=result,
        created_at=now,
        deadline=deadline,
    )

    # Push the *decision* back to the caller (the UI)
    return {"proposal_id": proposal_id, "decision": decision, "result": result}


@app.get("/proposals")
async def list_pending():
    """Return all proposals that are still waiting for human input."""
    pending = [
        {
            "proposal_id": p.proposal_id,
            "created_at": p.created_at,
            "deadline": p.deadline,
            "payload": p.payload,
        }
        for p in PROPOSALS.values()
        if p.response is None
    ]
    return {"pending": pending}


@app.post("/response")
async def submit_response(req: ResponseRequest):
    """Receive APPROVE / REJECT / CANCEL from the UI."""
    proposal = PROPOSALS.get(req.proposal_id)
    if not proposal:
        raise HTTPException(404, f"proposal {req.proposal_id} not found")

    if proposal.response is not None:
        raise HTTPException(400, "proposal already answered")

    # Store the human answer
    proposal.operator_id = req.operator_id
    proposal.response = req.response
    proposal.request_extra = req.request_extra
    proposal.notes = req.notes

    # Build the *final* decision that would have been published on
    # `autonomy.decisions` in the original architecture.
    final_decision = {
        "actionId": proposal.proposal_id,
        "type": proposal.payload["inputs"]["disaster"],
        "targetNode": "N/A",
        "risk": proposal.payload["inputs"]["risk"],
        "confidence": proposal.payload["inputs"]["confidence"],
        "decision": "AUTO" if req.response == "APPROVE" else "BLOCK",
        "justification": proposal.payload["inputs"],
        "policy": "default",
    }

    # In a pure‑local setup we just return the final decision.
    # (If downstream services need it they can import this module.)
    return {"final_decision": final_decision}


@app.post("/emergency")
async def emergency_stop(req: EmergencyRequest):
    """Global stop – mark all pending proposals as BLOCK."""
    now = time.time()
    for p in PROPOSALS.values():
        if p.response is None:
            p.response = "CANCEL"
            p.operator_id = req.operator_id
            p.notes = "Emergency stop triggered"

    # Return the acknowledgement
    return {"status": "emergency_stop_issued", "timestamp": now}


# ----------------------------------------------------------------------
# Background coroutine – deadline handling
# ----------------------------------------------------------------------
async def deadline_watcher():
    """Runs forever; expires proposals whose deadline passed."""
    while True:
        now = time.time()
        expired = [
            p.proposal_id
            for p in PROPOSALS.values()
            if p.response is None and p.deadline <= now
        ]
        for pid in expired:
            p = PROPOSALS[pid]
            # Auto‑escalate according to policy – here we simply BLOCK.
            p.response = "CANCEL"
            p.operator_id = "system"
            p.notes = "deadline_elapsed"
        await asyncio.sleep(0.5)   # check twice per second


# Startup hook – launch the watcher
@app.on_event("startup")
async def start_watcher():
    asyncio.create_task(deadline_watcher())
