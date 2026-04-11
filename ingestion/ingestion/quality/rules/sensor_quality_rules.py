# ingestion/ingestion/quality/rule/sensor_quality_rules.py

from typing import Dict, Any
from datetime import datetime, timezone

from ...contracts import ProcessedSensorData
from ...logger import get_logger

logger = get_logger(__name__)


class SensorQualityRules:
    """
    Sensor quality rules that evaluate the reliability and characteristics of sensors.

    Rules include:
    - Sensor trust scores
    - Calibration status
    - Operational history
    - Environmental conditions
    """

    def __init__(self):
        # Static trust scores for different sensor types (can be made dynamic)
        self.SENSOR_TRUST_SCORES = {
            "satellite": 0.95,
            "uav": 0.85,
            "seismic": 0.90,
            "iot": 0.70,
            "robot": 0.80,
            "lidar": 0.90,
            "crowd": 0.60  # Lower due to human variability
        }

        # Historical performance data (in real system, this would come from DB)
        self.SENSOR_PERFORMANCE_HISTORY = {
            "satellite-1": {"accuracy": 0.98, "uptime": 0.99},
            "uav-drone-42": {"accuracy": 0.92, "uptime": 0.95},
            "seismic-station-7": {"accuracy": 0.96, "uptime": 0.98}
        }

    async def evaluate_sensor_trust(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate base trust score for the sensor type.

        Returns:
            Dict with trust score and explanation
        """
        sensor_type = data.sensor_type
        base_trust = self.SENSOR_TRUST_SCORES.get(sensor_type, 0.5)  # Default 0.5 for unknown

        return {
            "trust_score": base_trust,
            "sensor_type": sensor_type,
            "source": "static_base_scores"
        }

    async def evaluate_calibration_status(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate sensor calibration status (simulated).

        Returns:
            Dict with calibration score and status
        """
        metadata = data.metadata
        sensor_characteristics = metadata.get('sensor_characteristics', {})
        sensor_id = sensor_characteristics.get('sensor_id', 'unknown')

        # In real system, check against calibration database
        # For now, simulate based on sensor type and some randomness
        import random

        if data.sensor_type in ['satellite', 'seismic', 'lidar']:
            # Professional sensors likely calibrated
            calibrated = random.random() > 0.1  # 90% chance calibrated
        elif data.sensor_type in ['uav', 'robot']:
            # Consumer/professional mix
            calibrated = random.random() > 0.3  # 70% chance calibrated
        else:
            # IoT/crowd sourced - lower calibration likelihood
            calibrated = random.random() > 0.7  # 30% chance calibrated

        calibration_score = 1.0 if calibrated else 0.6
        status = "calibrated" if calibrated else "needs_calibration"

        return {
            "calibration_score": calibration_score,
            "status": status,
            "sensor_id": sensor_id
        }

    async def evaluate_operational_history(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate sensor operational history and reliability.

        Returns:
            Dict with historical reliability score
        """
        metadata = data.metadata
        sensor_characteristics = metadata.get('sensor_characteristics', {})
        sensor_id = sensor_characteristics.get('sensor_id', f"{data.sensor_type}-unknown")

        # Check if we have historical data for this sensor
        if sensor_id in self.SENSOR_PERFORMANCE_HISTORY:
            history = self.SENSOR_PERFORMANCE_HISTORY[sensor_id]
            accuracy = history.get('accuracy', 0.8)
            uptime = history.get('uptime', 0.9)

            # Weighted average of accuracy and uptime
            history_score = 0.7 * accuracy + 0.3 * uptime
            source = "historical_database"
        else:
            # No history - use defaults based on sensor type
            base_scores = {
                "satellite": 0.9,
                "uav": 0.8,
                "seismic": 0.95,
                "iot": 0.7,
                "robot": 0.85,
                "lidar": 0.9,
                "crowd": 0.6
            }
            history_score = base_scores.get(data.sensor_type, 0.7)
            source = "default_for_type"

        return {
            "history_score": history_score,
            "source": source,
            "sensor_id": sensor_id
        }

    async def evaluate_environmental_conditions(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate environmental conditions affecting sensor performance.

        Returns:
            Dict with environmental impact score
        """
        processed_data = data.data
        metadata = data.metadata

        # Start with neutral score
        env_score = 1.0
        factors = []

        # Check for environmental indicators in data
        if data.sensor_type == "uav":
            # UAVs affected by weather
            battery = processed_data.get("battery_level", 100)
            if battery < 20:
                env_score *= 0.8
                factors.append("low_battery")

            # Altitude might indicate weather conditions
            altitude = processed_data.get("position", {}).get("altitude", 0)
            if altitude > 1000:  # High altitude flight
                env_score *= 0.9
                factors.append("high_altitude")

        elif data.sensor_type == "iot":
            # IoT sensors might report environmental data
            readings = processed_data.get("readings", {})
            for reading_name, reading_data in readings.items():
                if isinstance(reading_data, dict):
                    value = reading_data.get("value", 0)
                    unit = reading_data.get("unit", "")

                    # Temperature extremes affect sensor accuracy
                    if unit == "celsius":
                        if value < -20 or value > 50:
                            env_score *= 0.9
                            factors.append(f"extreme_temp_{value}C")

                    # Humidity extremes
                    elif unit == "percent" and "humidity" in reading_name.lower():
                        if value < 10 or value > 90:
                            env_score *= 0.95
                            factors.append(f"extreme_humidity_{value}%")

        elif data.sensor_type == "seismic":
            # Seismic sensors less affected by environment but check data quality
            events = processed_data.get("events", [])
            if len(events) == 0:
                env_score *= 0.7
                factors.append("no_events_detected")

        # Clamp score between 0.1 and 1.0
        env_score = max(0.1, min(1.0, env_score))

        return {
            "environmental_score": env_score,
            "affecting_factors": factors,
            "factor_count": len(factors)
        }

    async def evaluate_all(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Run all sensor quality evaluations.

        Returns:
            Combined sensor quality metrics
        """
        trust = await self.evaluate_sensor_trust(data)
        calibration = await self.evaluate_calibration_status(data)
        history = await self.evaluate_operational_history(data)
        environment = await self.evaluate_environmental_conditions(data)

        # Calculate weighted overall score
        overall_score = (
                0.4 * trust["trust_score"] +
                0.2 * calibration["calibration_score"] +
                0.25 * history["history_score"] +
                0.15 * environment["environmental_score"]
        )

        return {
            "overall_sensor_quality": overall_score,
            "trust": trust,
            "calibration": calibration,
            "history": history,
            "environment": environment
        }
