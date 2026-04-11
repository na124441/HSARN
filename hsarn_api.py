import sys
import os
import random
import json
import time
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Dict, Any

import uvicorn
import folium
from folium.plugins import LocateControl
from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import httpx
from hsarn.task_agent import TaskAgent

# --- Router Setup ---
router_v1 = APIRouter(prefix="/api/v1")

# --- In-Memory Mock Database ---
IN_MEMORY_GRAPH_NODES: List[Dict] = []

# --- Pydantic Models ---
class UserInputPayload(BaseModel):
    sensor_id: str
    sensor_type: str
    value: float

class AgentTaskingPayload(BaseModel):
    assets: List[Dict[str, Any]]
    scenario: str

class DangerZone(BaseModel):
    id: str
    lat: float
    lon: float
    radius: float
    risk: float
    confidence: float
    hazard_type: str
    timestamp: str

class MapNode(BaseModel):
    id: str
    position: Tuple[float, float, float]
    type: str
    last_update: str
    attributes: Dict[str, Any]

class MapView(BaseModel):
    nodes: List[MapNode]
    count: int

# --- Services ---
task_agent = TaskAgent()
RISK_ENGINE_URL = os.getenv("RISK_ENGINE_URL", "http://127.0.0.1:8001")

# --- Dynamic Tactical Registries ---
DYNAMIC_DANGER_ZONES: List[DangerZone] = []
THRESHOLD_CRITICAL = 0.8
THRESHOLD_WARNING = 0.5

# --- API Endpoints ---

@router_v1.post("/input/submit", summary="Accepts sensor data")
async def submit_user_input(payload: UserInputPayload):
    try:
        new_node = {
            "node_id": payload.sensor_id,
            "node_type": "sensor",
            "centroid_lat": float(hash(payload.sensor_id) % 10) / 100.0,
            "centroid_lon": float(hash(payload.sensor_id + "lon") % 10) / 100.0,
            "last_update_ts": datetime.utcnow().isoformat(),
            "attributes": {
                "reading": {"value": payload.value},
                "type": {"value": payload.sensor_type}
            }
        }
        global IN_MEMORY_GRAPH_NODES, DYNAMIC_DANGER_ZONES
        IN_MEMORY_GRAPH_NODES = [n for n in IN_MEMORY_GRAPH_NODES if n.get("node_id") != payload.sensor_id]
        IN_MEMORY_GRAPH_NODES.append(new_node)
        
        # --- Dynamic Danger Zone Trigger ---
        if payload.value >= THRESHOLD_WARNING:
            risk_val = min(payload.value, 1.0)
            hazard_zone = DangerZone(
                id=f"DZ_{payload.sensor_id}_{int(time.time())}",
                lat=new_node["centroid_lat"] + 40.712,
                lon=new_node["centroid_lon"] - -74.006, # Fix lon mapping
                radius=100 + (risk_val * 400),
                risk=risk_val,
                confidence=0.7 + (random.random() * 0.2),
                hazard_type=payload.sensor_type.upper(),
                timestamp=datetime.utcnow().isoformat()
            )
            # Add to registry (limit to avoid clutter)
            DYNAMIC_DANGER_ZONES.insert(0, hazard_zone)
            DYNAMIC_DANGER_ZONES = DYNAMIC_DANGER_ZONES[:10] # Keep last 10 hazards
            
        return {"status": "success", "message": f"Node {payload.sensor_id} updated. Hazard detected: {payload.value >= THRESHOLD_WARNING}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router_v1.get("/map/view", response_model=MapView)
async def get_map_view():
    try:
        nodes_for_ui = [MapNode(
            id=node_data.get('node_id', 'unknown'),
            position=(node_data.get('centroid_lon', 0.0), node_data.get('centroid_lat', 0.0), 0.0),
            type=node_data.get('node_type', 'generic'),
            last_update=node_data.get('last_update_ts', ''),
            attributes=node_data.get('attributes', {})
        ) for node_data in IN_MEMORY_GRAPH_NODES]
        return MapView(nodes=nodes_for_ui, count=len(nodes_for_ui))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router_v1.get("/status")
async def get_system_status():
    return {
        "state": "OPERATIONAL",
        "risk": 0.15 + (random.random() * 0.1),
        "last_update": datetime.utcnow().isoformat()
    }

@router_v1.post("/agent/tasking")
async def generate_agent_tasks(payload: AgentTaskingPayload):
    """
    Orchestrates the Autonomous Tasking flow:
    1. Call Risk Engine for each asset.
    2. Call LLM Task Agent with Risk Context.
    3. Return consolidated tasks.
    """
    try:
        # Pre-evaluate risks for assets against a central mission node
        risk_requests = []
        for asset in payload.assets:
            risk_requests.append({
                "action_id": f"task_{asset['type']}",
                "type": "TACTICAL_DEPLOYMENT",
                "target_node": "B001", # Central crisis hub mapping
                "agent_id": asset['type']
            })
            
        async with httpx.AsyncClient() as client:
            try:
                risk_response = await client.post(
                    f"{RISK_ENGINE_URL}/risk/evaluate_batch", 
                    json={"actions": risk_requests},
                    timeout=5.0
                )
                risk_data = risk_response.json().get('results', [])
            except Exception as e:
                print(f"Risk Engine Unavailable: {e}")
                risk_data = [{"risk": 0.5, "confidence": 0.5} for _ in payload.assets]

        # Generate LLM tasks
        tasks = task_agent.generate_tasks(payload.assets, payload.scenario, risk_data)
        
        # Merge risk data into the final result
        for i, task in enumerate(tasks):
            if i < len(risk_data):
                task['risk'] = risk_data[i]['risk']
                task['confidence'] = risk_data[i]['confidence']
                
        return {"status": "success", "tasks": tasks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Autonomous Tasking Failed: {str(e)}")

@router_v1.get("/map", response_class=HTMLResponse)
async def get_folium_map():
    """
    Generates a Folium map with tactical monochrome styling and device geolocation.
    """
    m = folium.Map(
        location=[40.7128, -74.0060],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True
    )

    # LocateControl for Device's Location detection
    LocateControl(
        auto_start=False,
        fly_to=True,
        keep_current_zoom_level=True,
        strings={"title": "Detect Tactical Position", "popup": "Current coordinates verified"}
    ).add_to(m)

    # Monochrome Filter and Pulsing Animation Injection
    monochrome_css = """
    <style>
        .leaflet-tile-container {
            filter: grayscale(1) invert(1) contrast(1.2) brightness(0.9) hue-rotate(180deg) !important;
        }
        .leaflet-container {
            background: #050b14 !important;
        }
        .leaflet-control-locate a {
            background-color: #1a2a3a !important;
            color: #00d2ff !important;
            border: 1px solid #00d2ff !important;
        }
        @keyframes pulse {
            0% { stroke-width: 2; stroke-opacity: 0.8; fill-opacity: 0.3; }
            50% { stroke-width: 6; stroke-opacity: 0.4; fill-opacity: 0.1; }
            100% { stroke-width: 2; stroke-opacity: 0.8; fill-opacity: 0.3; }
        }
        .pulse-zone {
            animation: pulse 2s infinite ease-in-out;
        }
    </style>
    """
    m.get_root().header.add_child(folium.Element(monochrome_css))

    # Add Mission Targets (Assets)
    for node in IN_MEMORY_GRAPH_NODES:
        lat = node.get("centroid_lat", 0) + 40.712
        lon = node.get("centroid_lon", 0) - 74.006
        folium.CircleMarker(
            [lat, lon],
            radius=8,
            popup=f"Tactical Asset: {node.get('node_id')}",
            color="#00d2ff",
            fill=True,
            fill_color="#00d2ff"
        ).add_to(m)
        
    # Add Dynamic Danger Zones
    for dz in DYNAMIC_DANGER_ZONES:
        color = "#ff4d4d" if dz.risk >= THRESHOLD_CRITICAL else "#ffa500"
        
        folium.Circle(
            location=[dz.lat, dz.lon],
            radius=dz.radius,
            popup=folium.Popup(f"""
                <div style='font-family:sans-serif; color:#fff; background:#222; padding:10px; border-radius:5px;'>
                    <h4 style='margin:0; color:{color};'>CRITICAL HAZARD</h4>
                    <hr style='border:0; border-top:1px solid #444;'>
                    <b>TYPE:</b> {dz.hazard_type}<br>
                    <b>RISK:</b> {round(dz.risk*100)}%<br>
                    <b>CONFIDENCE:</b> {round(dz.confidence*100)}%<br>
                    <small style='color:#888;'>TS: {dz.timestamp}</small>
                </div>
            """, max_width=250),
            color=color,
            fill=True,
            fill_color=color,
            weight=2,
            className="pulse-zone"
        ).add_to(m)

    return m._repr_html_()

# --- Main App ---
app = FastAPI(title="HSARN Tactical API", version="3.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router_v1)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
