from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime

from ingestion.api.schemas.sensor_schemas import SensorData
from ingestion.core.services.sensor_service import SensorService
from ingestion.core.repositories.sensor_repository import SensorRepository
from ingestion.core.repositories.sensor_data_repository import SensorDataRepository # Import new repository
from ingestion.core.models.sensor import Sensor, SensorStatus


# Dependency to get a SensorService instance
def get_sensor_service():
    # Instantiate both repositories
    sensor_repo = SensorRepository()
    sensor_data_repo = SensorDataRepository()
    return SensorService(sensor_repo, sensor_data_repo) # Pass both repositories

router = APIRouter(
    prefix="/sensors",
    tags=["sensors"],
    responses={404: {"description": "Not found"}},
)

@router.post("/ingest", response_model=dict, status_code=status.HTTP_202_ACCEPTED)
async def ingest_sensor_data_endpoint(
    sensor_data: SensorData,
    sensor_service: SensorService = Depends(get_sensor_service)
):
    """
    Ingest new sensor data into the system.
    """
    # Timestamp is now handled within the service's ingest_sensor_data method
    try:
        result = sensor_service.ingest_sensor_data(sensor_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/", response_model=List[Sensor])
async def list_all_sensors(
    status: Optional[SensorStatus] = None,
    sensor_service: SensorService = Depends(get_sensor_service)
):
    """
    Retrieve a list of all registered sensors, optionally filtered by status.
    """
    return sensor_service.list_sensors(status)

@router.get("/{sensor_id}", response_model=Sensor)
async def get_sensor_by_id(
    sensor_id: str,
    sensor_service: SensorService = Depends(get_sensor_service)
):
    """
    Retrieve details for a specific sensor by its ID.
    """
    sensor = sensor_service.get_sensor(sensor_id)
    if not sensor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sensor not found")
    return sensor

@router.post("/register", response_model=Sensor, status_code=status.HTTP_201_CREATED)
async def register_new_sensor(
    name: str,
    sensor_type: str,
    sensor_service: SensorService = Depends(get_sensor_service)
):
    """
    Register a new sensor with the system.
    """
    try:
        sensor = sensor_service.register_sensor(name, sensor_type)
        return sensor
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put("/{sensor_id}/status", response_model=Sensor)
async def update_sensor_status_endpoint(
    sensor_id: str,
    status: SensorStatus,
    sensor_service: SensorService = Depends(get_sensor_service)
):
    """
    Update the operational status of a sensor.
    """
    try:
        updated_sensor = sensor_service.update_status(sensor_id, status)
        return updated_sensor
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/data/all", response_model=List[SensorData])
async def get_all_ingested_data_endpoint(
    sensor_service: SensorService = Depends(get_sensor_service)
):
    """
    Retrieve all ingested sensor data readings.
    """
    return sensor_service.get_all_ingested_data()
