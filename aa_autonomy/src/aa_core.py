# src/aa_core.py   (renamed from src.cli – pure function)
from typing import Dict, Any
from .catalog import load_catalogue
from .scoring import autonomy_score
from .splitter import order_and_split
from .utils import filter_by_disaster

def evaluate_autonomy(
    disaster: str,
    catalogue_path: str,
    risk: float | None = None,
    confidence: float | None = None,
    model_path: str | None = None,
    input_json: str | None = None,
    device: str = "cpu"
) -> Dict[str, Any]:
    """
    Execute the full decision pipeline and return a structured dict that can be
    JSON‑serialized and sent to the UI.

    The function does **not** read/write files except the catalogue (or the
    optional model/input).  All heavy work is performed synchronously.

    Returns:
        {
            "tasks": {"human": [...], "assisted": [...], "autonomous": [...]},
            "resources": {...},
            "authorities": {...},
            "inputs": {"risk": <float>, "confidence": <float>, "disaster": <str>}
        }
    """
    # --- 1. Load catalogue -------------------------------------------------
    catalogue = load_catalogue(catalogue_path)

    # --- 2. Pick items for the requested disaster -------------------------
    tasks = filter_by_disaster(catalogue["tasks"], disaster)
    resources = filter_by_disaster(catalogue["resources"], disaster)
    authorities = filter_by_disaster(catalogue["authorities"], disaster)

    # --- 3. Resolve risk/confidence --------------------------------------
    # (same logic as the original CLI – use model if provided, else
    #  fallback to random/manual values)
    if model_path and input_json:
        # NOTE: the real predictor lives in the optional hsarn package.
        # Import lazily so the core can be used without that dependency.
        try:
            from hsarn.run_live_prediction import predict_latest_risk_and_confidence
            pred = predict_latest_risk_and_confidence(model_path, input_json, device)
            risk, confidence = pred["risk"], pred["confidence"]
        except Exception:                      # pragma: no‑cover
            risk = round(random.uniform(0.1, 0.9), 2)
            confidence = round(random.uniform(0.2, 0.95), 2)
    else:
        if risk is None:
            risk = round(random.uniform(0.1, 0.9), 2)
        if confidence is None:
            confidence = round(random.uniform(0.2, 0.95), 2)

    # --- 4. Validate (guard rails) ----------------------------------------
    if not (0 <= risk <= 1):
        raise ValueError("Risk must be between 0 and 1")
    if not (0 <= confidence <= 1):
        raise ValueError("Confidence must be between 0 and 1")

    # --- 5. Score & split -------------------------------------------------
    def annotate(items):
        out = []
        for it in items:
            score = autonomy_score(it["importance"], risk, confidence)
            out.append({**it, "autonomy_score": score})
        return out

    scored_tasks = annotate(tasks)
    scored_res = annotate(resources)
    scored_auth = annotate(authorities)

    t_h, t_a, t_aut = order_and_split(scored_tasks)
    r_h, r_a, r_aut = order_and_split(scored_res)
    a_h, a_a, a_aut = order_and_split(scored_auth)

    # --- 6. Build result ---------------------------------------------------
    return {
        "tasks": {
            "human": [i["name"] for i in t_h],
            "assisted": [i["name"] for i in t_a],
            "autonomous": [i["name"] for i in t_aut],
        },
        "resources": {
            "human": [i["type"] for i in r_h],
            "assisted": [i["type"] for i in r_a],
            "autonomous": [i["type"] for i in r_aut],
        },
        "authorities": {
            "human": [i["role"] for i in a_h],
            "assisted": [i["role"] for i in a_a],
            "autonomous": [i["role"] for i in a_aut],
        },
        "inputs": {"risk": risk, "confidence": confidence, "disaster": disaster},
    }
