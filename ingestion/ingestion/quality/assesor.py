# ingestion/ingestion/quality/assessor.py

from typing import Dict, Any
from datetime import datetime, timezone

from .rules.data_quality_rules import DataQualityRules
from .rules.file_quality_rules import FileQualityRules
from .rules.sensor_quality_rules import SensorQualityRules
from ..contracts import ProcessedSensorData, QualityReport
from ..logger import get_logger

logger = get_logger(__name__)


class QualityAssessor:
    """
    Main quality assessment orchestrator that combines all quality ruless.

    Evaluates:
    - Data quality (completeness, consistency, format)
    - File quality (integrity, size, freshness, format)
    - Sensor quality (trust, calibration, history, environment)
    """

    def __init__(self):
        self.data_ruless = DataQualityRules()
        self.file_ruless = FileQualityRules()
        self.sensor_ruless = SensorQualityRules()

    async def assess_quality(self, data: ProcessedSensorData) -> QualityReport:
        """
        Perform comprehensive quality assessment of processed sensor data.

        Args:
            data: ProcessedSensorData to assess

        Returns:
            QualityReport with scores and details
        """
        try:
            # Run all quality evaluations in parallel
            data_quality = await self.data_ruless.evaluate_all(data)
            file_quality = await self.file_ruless.evaluate_all(data)
            sensor_quality = await self.sensor_ruless.evaluate_all(data)

            # Calculate final weighted quality score
            final_quality_score = (
                    0.5 * data_quality["overall_data_quality"] +
                    0.3 * file_quality["overall_file_quality"] +
                    0.2 * sensor_quality["overall_sensor_quality"]
            )

            # Convert to confidence percentage (0-100)
            confidence_score = final_quality_score * 100

            # Calculate priority score (0-10 scale)
            priority_score = int(final_quality_score * 10)

            # Compile detailed results
            details = {
                "data_quality": data_quality,
                "file_quality": file_quality,
                "sensor_quality": sensor_quality,
                "assessment_timestamp": datetime.now(timezone.utc).isoformat()
            }

            logger.debug(
                "Quality assessment completed for %s: score=%.3f, confidence=%.1f%%, priority=%d",
                data.sensor_type, final_quality_score, confidence_score, priority_score
            )

            return QualityReport(
                quality_score=final_quality_score,
                confidence_score=confidence_score,
                priority_score=priority_score,
                details=details
            )

        except Exception as e:
            logger.exception("Quality assessment failed: %s", e)
            # Return conservative scores on failure
            return QualityReport(
                quality_score=0.5,
                confidence_score=50.0,
                priority_score=5,
                details={"error": str(e), "assessment_failed": True}
            )
