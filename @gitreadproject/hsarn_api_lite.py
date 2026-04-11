import os
import random
import json
import time
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any

import uvicorn
from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import httpx

# --- Lightweight Task Agent (Embedded version) ---
class TaskAgentLite:
    """
    Simplified Task Agent for the lightweight version.
    Doesn't require the full hsarn module structure.
    """
    def generate_tasks(self, assets: List[Dict], scenario: str, risk_data: List[Dict]) -> List[Dict]:
        tasks = []
        for i, asset in enumerate(assets):
            risk = risk_data[i]['risk'] if i < len(risk_data) else 0.5
            if risk > 0.7:
                action = f"RETREAT & SHIELD: High risk detected for {asset['type']}. Establish defensive perimeter."
            elif risk > 0.4:
                action = f"CAUTIOUS SCAN: Moderate risk. {asset['type']} should perform sensor calibration and slow advance."
            else:
                action = f"FULL DEPLOY: Risk optimal. {asset['type']} initiated high-tempo tactical maneuvers."
            
            tasks.append({
                "asset_id": asset['type'],
                "task": action
            })
        return tasks

# --- Router Setup ---
router_v1 = APIRouter(prefix="/api/v1")

# --- In-Memory Mock Database ---
IN_MEMORY_GRAPH_NODES: List[Dict] = []
DYNAMIC_DANGER_ZONES: List[Dict] = []
THRESHOLD_WARNING = 0.5

# --- Pydantic Models ---
class UserInputPayload(BaseModel):
    sensor_id: str
    sensor_type: str
    value: float

class AgentTaskingPayload(BaseModel):
    assets: List[Dict[str, Any]]
    scenario: str

# --- API Endpoints ---

@router_v1.post("/input/submit")
async def submit_user_input(payload: UserInputPayload):
    try:
        new_node = {
            "node_id": payload.sensor_id,
            "node_type": "sensor",
            "centroid_lat": float(hash(payload.sensor_id) % 10) / 100.0,
            "centroid_lon": float(hash(payload.sensor_id + "lon") % 10) / 100.0,
            "last_update_ts": datetime.utcnow().isoformat(),
            "attributes": {"reading": payload.value, "type": payload.sensor_type}
        }
        global IN_MEMORY_GRAPH_NODES, DYNAMIC_DANGER_ZONES
        IN_MEMORY_GRAPH_NODES = [n for n in IN_MEMORY_GRAPH_NODES if n.get("node_id") != payload.sensor_id]
        IN_MEMORY_GRAPH_NODES.append(new_node)
        
        if payload.value >= THRESHOLD_WARNING:
            risk_val = min(payload.value, 1.0)
            hazard_zone = {
                "id": f"DZ_{payload.sensor_id}_{int(time.time())}",
                "lat": new_node["centroid_lat"] + 40.712,
                "lon": new_node["centroid_lon"] - 74.006,
                "radius": 100 + (risk_val * 400),
                "risk": risk_val,
                "confidence": 0.7 + (random.random() * 0.2),
                "hazard_type": payload.sensor_type.upper(),
                "timestamp": datetime.utcnow().isoformat()
            }
            DYNAMIC_DANGER_ZONES.insert(0, hazard_zone)
            DYNAMIC_DANGER_ZONES = DYNAMIC_DANGER_ZONES[:10]
            
        return {"status": "success", "hazard": payload.value >= THRESHOLD_WARNING}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router_v1.get("/status")
async def get_system_status():
    return {
        "state": "OPERATIONAL",
        "risk": 0.15 + (random.random() * 0.1),
        "last_update": datetime.utcnow().isoformat(),
        "node_count": len(IN_MEMORY_GRAPH_NODES)
    }

@router_v1.post("/agent/tasking")
async def generate_agent_tasks(payload: AgentTaskingPayload):
    try:
        # Mock risk evaluation for the lite version
        risk_data = [{"risk": random.random(), "confidence": 0.8} for _ in payload.assets]
        agent = TaskAgentLite()
        tasks = agent.generate_tasks(payload.assets, payload.scenario, risk_data)
        
        for i, task in enumerate(tasks):
            task['risk'] = risk_data[i]['risk']
            task['confidence'] = risk_data[i]['confidence']
                
        return {"status": "success", "tasks": tasks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tasking Failed: {str(e)}")

# --- Main App ---
app = FastAPI(title="HSARN Tactical API (LITE)", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router_v1)

if __name__ == "__main__":
    print("Starting HSARN LITE API on port 8000...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
