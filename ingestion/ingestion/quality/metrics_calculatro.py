# ingestion/ingestion/quality/metrics_calculator.py

from typing import Dict, Any, List
from datetime import datetime, timezone
from collections import defaultdict
import statistics

from ..contracts import QualityReport
from ..logger import get_logger

logger = get_logger(__name__)


class MetricsCalculator:
    """
    Calculates aggregate quality metrics across multiple assessments.

    Provides:
    - Moving averages
    - Trend analysis
    - Distribution statistics
    - Alert generation
    """

    def __init__(self, window_size: int = 100):
        self.window_size = window_size
        self.history: List[QualityReport] = []
        self.sensor_stats = defaultdict(list)  # Per-sensor type stats

    async def add_assessment(self, report: QualityReport, sensor_type: str) -> None:
        """
        Add a quality assessment to the metrics history.

        Args:
            report: QualityReport to add
            sensor_type: Type of sensor for categorization
        """
        self.history.append(report)
        self.sensor_stats[sensor_type].append(report)

        # Maintain window size limit
        if len(self.history) > self.window_size:
            self.history.pop(0)
        if len(self.sensor_stats[sensor_type]) > self.window_size:
            self.sensor_stats[sensor_type].pop(0)

        logger.debug("Added quality assessment for %s. History size: %d", sensor_type, len(self.history))

    def _std_deviation(self, values: List[float]) -> float:
        """Calculate standard deviation."""
        if len(values) < 2:
            return 0.0
        return statistics.stdev(values)

    async def calculate_aggregates(self) -> Dict[str, Any]:
        """
        Calculate aggregate metrics across all recent assessments.

        Returns:
            Dict with summary statistics
        """
        if not self.history:
            return {"message": "No quality assessments recorded yet"}

        scores = [report.quality_score for report in self.history]
        confidences = [report.confidence_score for report in self.history]
        priorities = [report.priority_score for report in self.history]

        aggregates = {
            "total_assessments": len(scores),
            "average_quality_score": sum(scores) / len(scores),
            "average_confidence": sum(confidences) / len(confidences),
            "average_priority": sum(priorities) / len(priorities),
            "min_quality_score": min(scores),
            "max_quality_score": max(scores),
            "quality_score_std_dev": self._std_deviation(scores),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        return aggregates

    async def calculate_sensor_breakdown(self) -> Dict[str, Any]:
        """
        Calculate quality metrics broken down by sensor type.

        Returns:
            Dict with per-sensor statistics
        """
        breakdown = {}

        for sensor_type, reports in self.sensor_stats.items():
            if not reports:
                continue

            scores = [r.quality_score for r in reports]
            confidences = [r.confidence_score for r in reports]
            priorities = [r.priority_score for r in reports]

            breakdown[sensor_type] = {
                "count": len(reports),
                "avg_quality": sum(scores) / len(scores),
                "avg_confidence": sum(confidences) / len(confidences),
                "avg_priority": sum(priorities) / len(priorities),
                "min_quality": min(scores),
                "max_quality": max(scores)
            }

        return breakdown

    async def detect_anomalies(self, threshold: float = 0.3) -> List[Dict[str, Any]]:
        """
        Detect quality anomalies below threshold.

        Args:
            threshold: Quality score threshold for anomaly detection

        Returns:
            List of anomaly reports
        """
        anomalies = []

        for i, report in enumerate(self.history):
            if report.quality_score < threshold:
                anomalies.append({
                    "index": i,
                    "quality_score": report.quality_score,
                    "confidence": report.confidence_score,
                    "priority": report.priority_score,
                    "timestamp": report.details.get("assessment_timestamp", "unknown") if report.details else "unknown"
                })

        return anomalies

    async def get_trend_analysis(self, window: int = 10) -> Dict[str, Any]:
        """
        Analyze quality trends over recent assessments.

        Args:
            window: Number of recent assessments to analyze

        Returns:
            Dict with trend information
        """
        if len(self.history) < window:
            return {"message": f"Not enough data for {window}-point trend analysis"}

        recent_scores = [r.quality_score for r in self.history[-window:]]

        if len(recent_scores) < 2:
            slope = 0
            trend = "insufficient_data"
        else:
            # Simple linear regression slope approximation
            x_vals = list(range(len(recent_scores)))
            n = len(x_vals)
            sum_x = sum(x_vals)
            sum_y = sum(recent_scores)
            sum_xy = sum(x * y for x, y in zip(x_vals, recent_scores))
            sum_xx = sum(x * x for x in x_vals)

            denominator = n * sum_xx - sum_x * sum_x
            if denominator == 0:
                slope = 0
            else:
                slope = (n * sum_xy - sum_x * sum_y) / denominator

            if slope > 0.01:
                trend = "improving"
            elif slope < -0.01:
                trend = "degrading"
            else:
                trend = "stable"

        return {
            "window_size": window,
            "recent_scores": recent_scores,
            "slope": slope,
            "trend": trend,
            "latest_score": recent_scores[-1] if recent_scores else None
        }

    async def generate_alerts(self) -> List[Dict[str, Any]]:
        """
        Generate alerts based on quality thresholds and trends.

        Returns:
            List of alert dictionaries
        """
        alerts = []

        # Low quality alert
        low_quality_reports = await self.detect_anomalies(threshold=0.4)
        if low_quality_reports:
            alerts.append({
                "type": "low_quality",
                "severity": "warning",
                "count": len(low_quality_reports),
                "message": f"{len(low_quality_reports)} recent assessments below quality threshold"
            })

        # Trend degradation alert
        trend_analysis = await self.get_trend_analysis(window=10)
        if trend_analysis.get("trend") == "degrading":
            alerts.append({
                "type": "quality_degradation",
                "severity": "warning",
                "message": "Quality trend is degrading over last 10 assessments"
            })

        # Sensor-specific alerts
        sensor_breakdown = await self.calculate_sensor_breakdown()
        for sensor_type, stats in sensor_breakdown.items():
            if stats["avg_quality"] < 0.5:
                alerts.append({
                    "type": "sensor_quality_issue",
                    "severity": "warning",
                    "sensor_type": sensor_type,
                    "message": f"{sensor_type} sensors averaging low quality ({stats['avg_quality']:.2f})"
                })

        return alerts

    async def get_full_metrics_report(self) -> Dict[str, Any]:
        """
        Generate a complete metrics report combining all analyses.

        Returns:
            Comprehensive metrics report
        """
        return {
            "aggregates": await self.calculate_aggregates(),
            "sensor_breakdown": await self.calculate_sensor_breakdown(),
            "anomalies": await self.detect_anomalies(),
            "trend_analysis": await self.get_trend_analysis(),
            "alerts": await self.generate_alerts(),
            "generated_at": datetime.now(timezone.utc).isoformat()
        }
