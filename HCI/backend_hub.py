import os
import sys
import json
import logging
import asyncio
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

# Set up logging for the Hub
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("HCI_Hub")

# Ensure the root HSARN directory is in the path to allow cross-module imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# -------------------------------------------------------------------------
# 1. MOCK INGESTION IMPORTS (Replace with actual imports when ready)
# -------------------------------------------------------------------------
# try:
#     from ingestion.core.data_processor import process_sensor_data
#     from ingestion.api.server import trigger_ingestion
# except ImportError:
#     logger.warning("Ingestion module not fully available. Using mock ingestion functions.")

class IngestionInterface:
    @staticmethod
    def ingest_sensor_data(sensor_id: str, data_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulates ingesting data from a drone or field sensor.
        """
        logger.info(f"[INGESTION] Received {data_type} from {sensor_id}")
        # In real life, this would validate and push to Kafka
        return {"status": "success", "event_id": f"evt-{sensor_id}-123", "processed": True}

    @staticmethod
    def get_ingestion_status() -> Dict[str, Any]:
        return {"active_sensors": 4, "messages_per_sec": 120, "kafka_queue": "healthy"}

# -------------------------------------------------------------------------
# 2. WORLD MODEL BUILDER IMPORTS
# -------------------------------------------------------------------------
try:
    # Importing the core graph operations from world_model_builder
    from world_model_builder.src.world_model_builder.models.world_graph import WorldGraph
    from world_model_builder.src.world_model_builder.models.node import WorldNode
    from world_model_builder.src.world_model_builder.models.attribute import Attribute
    # Initialize a shared in-memory graph (or connect to persistence)
    shared_world_graph = WorldGraph()
    HAS_WMB = True
except ImportError as e:
    logger.warning(f"World Model Builder not found in path: {e}. Graph features will be limited.")
    HAS_WMB = False
    shared_world_graph = None

class WorldModelInterface:
    @staticmethod
    def add_or_update_node(node_id: str, node_type: str, properties: Dict[str, Any]) -> Dict[str, Any]:
        """Updates the digital twin/world graph."""
        if HAS_WMB and shared_world_graph is not None:
            # Note: actual Node implementation might require specific params
            try:
                new_node = WorldNode(node_id=node_id, node_type=node_type)
                # Map raw properties to probabilistic Attributes
                for key, val in properties.items():
                    attr = Attribute(
                        name=key, 
                        distribution_type="Scalar", 
                        parameters={"value": val}
                    )
                    new_node.set_attribute(attr)
                
                shared_world_graph.add_node(new_node)
                logger.info(f"[WORLD_MODEL] Updated graph node: {node_id}")
                return {"status": "success", "node": node_id}
            except Exception as e:
                logger.error(f"Failed to add node: {e}")
                return {"status": "error", "message": str(e)}
        return {"status": "mock_success", "node": node_id}

    @staticmethod
    def get_graph_summary() -> Dict[str, Any]:
        if HAS_WMB and shared_world_graph is not None:
            nodes = shared_world_graph.get_all_nodes()
            return {"total_nodes": len(nodes), "status": "active"}
        return {"total_nodes": 0, "status": "mock"}

# -------------------------------------------------------------------------
# 3. RISK ASSESSMENT ENGINE IMPORTS
# -------------------------------------------------------------------------
try:
    # Direct import of the core evaluation logic bypassing the REST/gRPC layer
    from hsarn.risk_assessment_engine.core.risk_evaluator import evaluate_action, Action as RiskAction
    HAS_RISK = True
except ImportError as e:
    logger.warning(f"Risk Assessment Engine core not found: {e}. Risk calculations will be mocked.")
    HAS_RISK = False

class RiskEngineInterface:
    @staticmethod
    def calculate_action_risk(action_id: str, action_type: str, target_node: str, params: Dict=None) -> Dict[str, Any]:
        """Evaluates how dangerous a specific drone/robot action is."""
        logger.info(f"[RISK_ENGINE] Evaluating {action_type} on {target_node}")
        
        if HAS_RISK:
            try:
                action = RiskAction(
                    action_id=action_id,
                    type=action_type,
                    target_node_id=target_node,
                    params=params or {}
                )
                result = evaluate_action(action)
                return {
                    "action_id": result.action_id,
                    "risk_score": result.risk,
                    "confidence": result.confidence,
                    "justification": result.justification
                }
            except Exception as e:
                logger.error(f"Risk evaluation failed: {e}")
                return {"error": str(e)}
                
        # Fallback Mock
        import random
        return {
            "action_id": action_id,
            "risk_score": round(random.uniform(0.1, 0.9), 2),
            "confidence": 0.85,
            "justification": ["Mocked risk calculation (Engine not loaded)."]
        }

# -------------------------------------------------------------------------
# 4. AA AUTONOMY IMPORTS
# -------------------------------------------------------------------------
try:
    from aa_autonomy.src.aa_core import evaluate_autonomy
    HAS_AUTONOMY = True
except ImportError as e:
    logger.warning(f"AA Autonomy core not found: {e}. Autonomy will be mocked.")
    HAS_AUTONOMY = False

class AutonomyInterface:
    @staticmethod
    def get_recommended_action(current_state_summary: Dict[str, Any], risk_tolerance: float) -> Dict[str, Any]:
        """Asks the autonomy layer what the robot should do next based on the world state."""
        logger.info(f"[AUTONOMY] Requesting decision with risk tolerance {risk_tolerance}")
        if HAS_AUTONOMY:
            try:
                # Construct path to catalogue relative to this file
                base_dir = os.path.dirname(os.path.abspath(__file__))
                catalogue_path = os.path.join(base_dir, "..", "aa_autonomy", "catalogue", "disaster_autonomy_catalogue.json")
                
                # We assume a 'fire' disaster base for this cycle, could be dynamic.
                result = evaluate_autonomy(
                    disaster="fire",
                    catalogue_path=catalogue_path,
                    risk=risk_tolerance,
                    confidence=0.85
                )
                
                # Extract first autonomous or assisted task for recommendation
                recommended_action = "IDLE"
                tasks = result.get("tasks", {})
                if tasks.get("autonomous"):
                    recommended_action = tasks["autonomous"][0]
                elif tasks.get("assisted"):
                    recommended_action = tasks["assisted"][0]
                elif tasks.get("human"):
                    recommended_action = tasks["human"][0]
                    
                return {
                    "recommended_action": recommended_action,
                    "target": "B001",
                    "reasoning": "Recommended by autonomy engine.",
                    "requires_human_approval": risk_tolerance < 0.5 or recommended_action in tasks.get("human", []) + tasks.get("assisted", []),
                    "full_autonomy_result": {
                        "risk": result.get("risk", risk_tolerance),
                        "confidence": result.get("confidence", 0.85),
                        "decision": result.get("decision", "human"),
                        "tasks": result.get("tasks", {}),
                        "resources_needed": result.get("resources_needed", {})
                    }
                }
            except Exception as e:
                logger.error(f"Autonomy evaluation failed: {e}")
                
        # Fallback Mock Autonomy
        logger.warning("[AUTONOMY] Using fallback mock autonomy")
        return {
            "recommended_action": "ENTER_BUILDING",
            "target": "B001",
            "reasoning": "Highest priority target within acceptable risk bounds. (MOCK)",
            "requires_human_approval": risk_tolerance < 0.5
        }

# =========================================================================
# CENTRAL HCI HUB FACADE
# =========================================================================

class HCIBackendHub:
    """
    The unified Facade class that combining all 4 sub-systems into a single interface.
    The HCI frontend (React/Vue/etc) should only ever need to talk to this class.
    """
    
    def __init__(self):
        self.ingestion = IngestionInterface()
        self.world_model = WorldModelInterface()
        self.risk_engine = RiskEngineInterface()
        self.autonomy = AutonomyInterface()
        logger.info("HCI Backend Hub Initialized.")

    def run_full_decision_cycle(self, sensor_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        A macro-function that runs data through the entire pipeline:
        Ingest -> Update Graph -> Assess Risk -> Decide Action
        """
        cycle_results = {}
        
        # 1. Ingest Data
        ingest_res = self.ingestion.ingest_sensor_data(
            sensor_id=sensor_payload.get("sensor_id", "unknown"),
            data_type=sensor_payload.get("type", "telemetry"),
            payload=sensor_payload
        )
        cycle_results["ingestion"] = ingest_res
        
        # 2. Update World Model
        target_id = sensor_payload.get("target_id", "LOC_001")
        wm_res = self.world_model.add_or_update_node(
            node_id=target_id,
            node_type="BUILDING",
            properties=sensor_payload.get("data", {})
        )
        cycle_results["world_model"] = wm_res
        
        # 3. Ask Autonomy what to do next based on the new data
        auto_res = self.autonomy.get_recommended_action(
            current_state_summary=cycle_results["world_model"],
            risk_tolerance=0.7
        )
        cycle_results["autonomy_recommendation"] = auto_res
        
        # 4. Evaluate the risk of that specific recommendation
        risk_res = self.risk_engine.calculate_action_risk(
            action_id="auto-gen-001",
            action_type=auto_res.get("recommended_action", "IDLE"),
            target_node=auto_res.get("target", target_id)
        )
        cycle_results["risk_assessment"] = risk_res
        
        # 5. Final determination
        is_safe = risk_res.get("risk_score", 1.0) < 0.7
        cycle_results["final_decision"] = "EXECUTE" if is_safe else "REQUEST_HUMAN_INTERVENTION"
        
        return cycle_results

# Example Usage (Can be removed or commented out)
if __name__ == "__main__":
    hub = HCIBackendHub()
    
    # Simulate a drone sending a lidar scan of a building
    dummy_sensor_data = {
        "sensor_id": "drone-alpha",
        "type": "LIDAR_SCAN",
        "target_id": "B002",
        "data": {
            "structural_damage": 0.4,
            "has_survivors": True
        }
    }
    
    print("\n--- Running Full Pipeline Cycle ---")
    results = hub.run_full_decision_cycle(dummy_sensor_data)
    print(json.dumps(results, indent=2))
