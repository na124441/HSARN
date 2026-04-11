# ingestion/hsarn/core/services/dashboard_service.py

from __future__ import annotations

from typing import Dict, Any, List
from datetime import datetime

from hsarn_inputv1.ingestion.core.services.system_service import SystemService
from hsarn_inputv1.ingestion.core.services.pipeline_services import PipelineService
from hsarn_inputv1.ingestion.core.services.sensor_service import SensorService
from hsarn_inputv1.ingestion.core.repositories.sensor_repository import SensorRepository


class DashboardService:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.system_srv = SystemService(config)
        self.pipeline_srv = PipelineService(config)
        
        # Initialize SensorRepository
        # We try to extract a path from config if available, else default
        storage_cfg = config.get("storage", {}) if hasattr(config, "get") else {}
        sensor_db_path = storage_cfg.get("sensor_db_path", "data/sensors.json")
        
        self.sensor_repo = SensorRepository(db_path=sensor_db_path)
        self.sensor_srv = SensorService(self.sensor_repo)

    def get_system_health(self) -> Dict[str, Dict[str, Any]]:
        return self.system_srv.check_health()

    def get_pipeline_status(self) -> Dict[str, int]:
        return self.pipeline_srv.get_status()

    def get_sensor_overview(self) -> Dict[str, Any]:
        all_sensors = self.sensor_srv.list_sensors()
        total = len(all_sensors)
        
        def get_trust(sensor):
            return sensor.metadata.get("trust_score", 0) if sensor.metadata else 0

        top = sorted(all_sensors, key=get_trust, reverse=True)[:3]
        
        return {
            "total": total,
            "top": [
                {
                    "sensor_id": s.id,
                    "type": s.type.value if hasattr(s.type, "value") else str(s.type),
                    "trust": float(get_trust(s))
                } 
                for s in top
            ],
        }

    def get_timestamp(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def get_recent_logs(self, lines: int = 10) -> List[str]:
        """Simulated log tail – in real life pull from file or logger."""
        import random
        fake_logs = [
            "INFO  Connected to UAV-001",
            "WARN  Low battery on sensor SAT-002",
            "ERROR Failed to validate record R-00123",
            "INFO  Quality check passed for record R-00124",
            "WARN  Disk usage at 85%",
            "INFO  Sensor S-LIDAR-01 online",
            "ERROR Connection timeout to MQTT broker",
            "INFO  Backup completed successfully",
        ]
        return random.choices(fake_logs, k=lines)
