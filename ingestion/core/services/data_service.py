# ingestion/hsarn/core/services/data_service.py

from __future__ import annotations

from typing import List, Dict, Any, Optional
import json
import csv
from datetime import datetime
from hsarn_inputv1.ingestion.core.repositories.data_repository import DataRepository
from hsarn_inputv1.ingestion.core.repositories.sensor_repository import SensorRepository
from hsarn_inputv1.ingestion.core.models.data_record import DataRecord
from hsarn_inputv1.ingestion.cli.logger import get_logger

logger = get_logger(__name__)

class DataService:
    """
    Service layer for managing sensor data records.

    Responsibilities:
    - Ingest raw sensor data from various sources
    - List/query stored records
    - Export records to external formats (CSV, JSON)
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the data service with configuration and repositories.

        :param config: Global configuration dictionary
        """
        self.config = config
        self.data_repo = DataRepository(config)
        self.sensor_repo = SensorRepository(config)

    def ingest_from_source(self, connector_type: str, source: str) -> None:
        """
        Ingest data from a given source using a connector.

        This is a simplified version. In practice, you would:
        - Dynamically load the correct connector
        - Run validation/processing pipeline
        - Store via StorageFacade

        For now, we simulate ingestion.
        """
        logger.info(f"Ingesting data from {connector_type} source: {source}")
        # Simulate ingestion
        fake_record = DataRecord(
            record_id=f"rec-{int(datetime.now().timestamp())}",
            sensor_id="SIM-001",
            timestamp=datetime.now(),
            payload=b"fake binary data",
            metadata={"source": connector_type, "origin": source},
            quality_score=0.95,
            status="VALID"
        )
        self.data_repo.save(fake_record)
        logger.info("Ingestion completed.")

    def list_records(self, sensor_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List stored data records, optionally filtered by sensor.

        :param sensor_id: Filter records by sensor ID
        :return: List of record dictionaries (ready for CLI output)
        """
        logger.debug(f"Listing records for sensor: {sensor_id}")
        records = self.data_repo.list_records(sensor_id=sensor_id)
        return [
            {
                "record_id": r.record_id,
                "sensor_id": r.sensor_id,
                "timestamp": r.timestamp,
                "quality_score": r.quality_score,
                "status": r.status,
                "payload": r.payload,
            }
            for r in records
        ]

    def export_records(self, path: str, sensor_id: Optional[str] = None) -> None:
        """
        Export records to a file (CSV or JSON based on extension).

        :param path: Output file path
        :param sensor_id: Optional filter by sensor ID
        """
        logger.info(f"Exporting records to {path}")
        records = self.list_records(sensor_id=sensor_id)

        if path.endswith(".csv"):
            with open(path, "w", newline="", encoding="utf-8") as f:
                if not records:
                    f.write("No records to export.\n")
                    return
                writer = csv.DictWriter(f, fieldnames=records[0].keys())
                writer.writeheader()
                for record in records:
                    # Convert non-serializable fields
                    row = {
                        k: v.isoformat() if isinstance(v, datetime)
                           else v.hex() if isinstance(v, bytes)
                           else str(v)
                        for k, v in record.items()
                    }
                    writer.writerow(row)
        elif path.endswith(".json"):
            serializable_records = []
            for record in records:
                row = {}
                for k, v in record.items():
                    if isinstance(v, datetime):
                        row[k] = v.isoformat()
                    elif isinstance(v, bytes):
                        row[k] = v.hex()
                    else:
                        row[k] = v
                serializable_records.append(row)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(serializable_records, f, indent=2)
        else:
            raise ValueError("Unsupported export format. Use .csv or .json")

        logger.info(f"Exported {len(records)} records to {path}")
