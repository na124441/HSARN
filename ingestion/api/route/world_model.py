from fastapi import APIRouter, Depends, HTTPException, status
from pathlib import Path

from ingestion.api.schemas.world_model_schemas import WorldGraph
from ingestion.core.services.world_model_service import WorldModelService

router = APIRouter(
    prefix="/world-model",
    tags=["world-model"],
    responses={404: {"description": "Not found"}},
)

# Dependency to get a WorldModelService instance
def get_world_model_service():
    # Assuming sensor_data.json is in the 'data' directory relative to the project root
    # Adjust this path as necessary for your project structure
    data_path = Path("data/sensor_data.json")
    return WorldModelService(sensor_data_path=data_path)

@router.post("/build", response_model=WorldGraph, status_code=status.HTTP_200_OK)
async def build_world_model_endpoint(
    world_model_service: WorldModelService = Depends(get_world_model_service)
):
    """
    Builds and returns the world model graph based on ingested sensor data.
    """
    try:
        world_graph = world_model_service.build_world_model()
        return world_graph
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
