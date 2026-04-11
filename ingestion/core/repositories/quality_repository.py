"""
Quality repository implementation for managing quality metrics.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from uuid import UUID
import uuid
from .base import BaseRepository
from ..models.qualtiy_metrics import QualityMetric, MetricType
from ..models.enums import IngestionMethod


class QualityRepository(BaseRepository):
    """
    Repository for managing quality metrics.

    Handles persistence of quality metric objects.
    """

    def __init__(self, db_path: str = "data/quality_metrics.json", auto_save: bool = True):
        """
        Initialize the quality repository.

        Args:
            db_path: Path to the quality metrics file
            auto_save: Whether to automatically save changes
        """
        super().__init__(db_path, auto_save)

    def save(self, metric: QualityMetric) -> QualityMetric:
        """
        Save a quality metric.

        Args:
            metric: Quality metric object to save

        Returns:
            The saved quality metric object
        """
        if not metric.id:
            metric.id = uuid.uuid4()

        # Evaluate health status
        metric.update_health_status()

        # Convert to dictionary for storage
        metric_data = metric.model_dump(mode='json')

        # Save to repository
        self._data[str(metric.id)] = metric_data

        if self.auto_save:
            self._save_data()

        return metric

    def get_by_id(self, metric_id: UUID) -> Optional[QualityMetric]:
        """
        Get a quality metric by ID.

        Args:
            metric_id: ID of the quality metric to retrieve

        Returns:
            The quality metric object if found, None otherwise
        """
        metric_data = self._data.get(str(metric_id))
        if metric_data:
            return QualityMetric(**metric_data)
        return None

    def list_all(self) -> List[QualityMetric]:
        """
        List all quality metrics.

        Returns:
            List of quality metric objects
        """
        return [QualityMetric(**data) for data in self._data.values()]

    def list_by_sensor(self, sensor_id: str) -> List[QualityMetric]:
        """
        List quality metrics for a specific sensor.

        Args:
            sensor_id: ID of the sensor

        Returns:
            List of quality metrics for the sensor
        """
        return [m for m in self.list_all() if m.sensor_id == sensor_id]

    def list_by_data_record(self, record_id: UUID) -> List[QualityMetric]:
        """
        List quality metrics for a specific data record.

        Args:
            record_id: ID of the data record

        Returns:
            List of quality metrics for the data record
        """
        return [m for m in self.list_all() if str(m.data_record_id) == str(record_id)]

    def get_by_type(self, metric_type: MetricType) -> List[QualityMetric]:
        """
        Get quality metrics by type.

        Args:
            metric_type: Type of metrics to retrieve

        Returns:
            List of quality metrics of the specified type
        """
        return [m for m in self.list_all() if m.metric_type == metric_type]

    def get_recent_metrics(self, sensor_id: str, days: int = 7) -> List[QualityMetric]:
        """
        Get recent quality metrics for a sensor.

        Args:
            sensor_id: ID of the sensor
            days: Number of days to look back

        Returns:
            List of recent quality metrics
        """
        start_time = datetime.utcnow() - timedelta(days=days)
        return [m for m in self.list_by_sensor(sensor_id)
                if m.timestamp >= start_time]

    def get_quality_history(self, sensor_id: str, days: int = 30) -> List[QualityMetric]:
        """
        Get quality history for a sensor.

        Args:
            sensor_id: ID of the sensor
            days: Number of days of history to retrieve

        Returns:
            List of quality metrics for the specified time period
        """
        start_time = datetime.utcnow() - timedelta(days=days)
        return [m for m in self.list_by_sensor(sensor_id)
                if m.timestamp >= start_time]

    def get_quality_summary(self, sensor_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get quality summary statistics.

        Args:
            sensor_id: Optional sensor ID to filter by

        Returns:
            Dictionary containing quality statistics
        """
        metrics = self.list_all()
        if sensor_id:
            metrics = [m for m in metrics if m.sensor_id == sensor_id]

        if not metrics:
            return {
                "total_metrics": 0,
                "average_quality": 0.0,
                "healthy_count": 0,
                "unhealthy_count": 0,
                "metric_types": {}
            }

        # Calculate averages by metric type
        metric_groups = {}
        for metric in metrics:
            mt = metric.metric_type.value
            if mt not in metric_groups:
                metric_groups[mt] = []
            metric_groups[mt].append(metric.metric_value)

        averages = {k: round(sum(v) / len(v), 4) for k, v in metric_groups.items()}

        # Count healthy/unhealthy
        healthy_count = sum(1 for m in metrics if m.is_healthy)
        unhealthy_count = len(metrics) - healthy_count

        return {
            "total_metrics": len(metrics),
            "average_quality_by_type": averages,
            "healthy_count": healthy_count,
            "unhealthy_count": unhealthy_count,
            "metric_types": list(metric_groups.keys())
        }

    def get_unhealthy_metrics(self) -> List[QualityMetric]:
        """
        Get all unhealthy metrics.

        Returns:
            List of quality metrics that are marked as unhealthy
        """
        return [m for m in self.list_all() if m.is_healthy is False]

    def get_highest_risk_metrics(self, limit: int = 10) -> List[QualityMetric]:
        """
        Get metrics with the highest risk (lowest health scores).

        Args:
            limit: Maximum number of high-risk metrics to return

        Returns:
            List of high-risk quality metrics
        """
        # Sort by metric_value (lower values = higher risk)
        all_metrics = sorted(self.list_all(), key=lambda m: m.metric_value)
        return all_metrics[:limit]

    def delete(self, metric_id: UUID) -> bool:
        """
        Delete a quality metric from the repository.

        Args:
            metric_id: ID of the quality metric to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        if str(metric_id) in self._data:
            del self._data[str(metric_id)]
            if self.auto_save:
                self._save_data()
            return True
        return False

    def get_data_record_quality(self, record_id: UUID) -> List[QualityMetric]:
        """
        Get all quality metrics for a specific data record.

        Args:
            record_id: ID of the data record

        Returns:
            List of quality metrics for the data record
        """
        return [m for m in self.list_all() if str(m.data_record_id) == str(record_id)]

    def get_overall_quality_score(self, sensor_id: str) -> float:
        """
        Calculate the overall quality score for a sensor.

        Args:
            sensor_id: ID of the sensor

        Returns:
            Overall quality score (0.0 to 1.0)
        """
        metrics = self.get_quality_history(sensor_id, days=7)
        if not metrics:
            return 0.0

        # Calculate average of all metric values
        total = sum(m.metric_value for m in metrics)
        return round(total / len(metrics), 4)

    def get_sensor_quality_trend(self, sensor_id: str, days: int = 30) -> Dict[str, Any]:
        """
        Get quality trend data for a sensor.

        Args:
            sensor_id: ID of the sensor
            days: Number of days of trend data to retrieve

        Returns:
            Dictionary containing quality trend information
        """
        metrics = self.get_quality_history(sensor_id, days=days)
        if not metrics:
            return {
                "trend": "stable",
                "average_score": 0.0,
                "data_points": 0,
                "daily_averages": {}
            }

        # Group metrics by date
        daily_averages = {}
        for metric in metrics:
            date_key = metric.timestamp.strftime("%Y-%m-%d")
            if date_key not in daily_averages:
                daily_averages[date_key] = []
            daily_averages[date_key].append(metric.metric_value)

        # Calculate daily averages
        daily_averages = {date: round(sum(values) / len(values), 4)
                          for date, values in daily_averages.items()}

        # Determine trend
        dates = sorted(daily_averages.keys())
        if len(dates) < 2:
            trend = "stable"
        else:
            first = daily_averages[dates[0]]
            last = daily_averages[dates[-1]]
            if last > first * 1.1:  # >10% increase
                trend = "improving"
            elif last < first * 0.9:  # >10% decrease
                trend = "declining"
            else:
                trend = "stable"

        return {
            "trend": trend,
            "average_score": round(sum(daily_averages.values()) / len(daily_averages), 4),
            "data_points": len(metrics),
            "daily_averages": daily_averages
        }

    def get_quality_distribution(self, sensor_id: Optional[str] = None) -> Dict[str, int]:
        """
        Get distribution of quality metrics by health status.

        Args:
            sensor_id: Optional sensor ID to filter by

        Returns:
            Dictionary with counts for each health status
        """
        metrics = self.list_all() if sensor_id is None else self.list_by_sensor(sensor_id)

        distribution = {
            "healthy": 0,
            "unhealthy": 0,
            "unknown": 0
        }

        for metric in metrics:
            if metric.is_healthy is True:
                distribution["healthy"] += 1
            elif metric.is_healthy is False:
                distribution["unhealthy"] += 1
            else:
                distribution["unknown"] += 1

        return distribution

    def clear(self):
        """
        Clear all quality metrics from the repository.
        """
        self._data = {}
        if self.auto_save:
            self._save_data()
