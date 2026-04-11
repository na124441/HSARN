# ingestion/hsarn/core/services/pipeline_service.py

from __future__ import annotations

from typing import Dict, Any, List
import asyncio
import time
from datetime import datetime
from hsarn_inputv1.ingestion.cli.logger import get_logger

logger = get_logger(__name__)

class PipelineService:
    """
    Service layer for managing the ingestion pipeline lifecycle.

    Responsibilities:
    - Start/stop the pipeline
    - Monitor pipeline status
    - Simulate ingestion workflow (for demo purposes)
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the pipeline service.

        :param config: Global configuration dictionary
        """
        self.config = config
        self.running = False
        self.stats = {
            "ingested": 0,
            "validated": 0,
            "processed": 0,
            "quality_ok": 0,
        }

    def start_once(self) -> None:
        """
        Run a single ingestion cycle.
        """
        logger.info("Starting one-time ingestion pipeline...")
        self.running = True
        try:
            # Simulate ingestion steps
            self.stats["ingested"] += 5
            time.sleep(0.2)
            self.stats["validated"] += 5
            time.sleep(0.2)
            self.stats["processed"] += 5
            time.sleep(0.2)
            self.stats["quality_ok"] += 4  # Simulate one failure
            logger.info("Ingestion cycle completed.")
        finally:
            self.running = False

    def start_watch(self) -> None:
        """
        Start a continuous ingestion loop (simulated).
        """
        logger.info("Starting continuous ingestion pipeline...")
        self.running = True
        try:
            while self.running:
                # Simulate processing a batch
                batch_size = 3
                self.stats["ingested"] += batch_size
                time.sleep(1)
                self.stats["validated"] += batch_size
                time.sleep(0.5)
                self.stats["processed"] += batch_size
                time.sleep(0.5)
                self.stats["quality_ok"] += batch_size - 1  # Simulate occasional failure
                logger.debug(f"Processed batch of {batch_size} records.")
        except KeyboardInterrupt:
            logger.info("Pipeline interrupted by user.")
        finally:
            self.running = False
            logger.info("Pipeline stopped.")

    def stop(self) -> None:
        """
        Stop the currently running pipeline.
        """
        logger.info("Stopping pipeline...")
        self.running = False

    def get_status(self) -> Dict[str, int]:
        """
        Get current pipeline statistics.

        :return: Dictionary of counters
        """
        logger.debug("Fetching pipeline status.")
        return self.stats.copy()
