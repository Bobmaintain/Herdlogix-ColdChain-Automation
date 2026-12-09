from datetime import datetime


class SensorValidator:
    REQUIRED_FIELDS = (
        "timestamp", "truck_id", "route",
        "temperature_c", "humidity_percent",
    )

    def validate(self, reading):
        if not isinstance(reading, dict):
            return False, "Reading must be a dictionary"

        for field in self.REQUIRED_FIELDS:
            if field not in reading or reading[field] is None:
                return False, f"Missing field: {field}"

        if not str(reading["truck_id"]).strip():
            return False, "Invalid truck ID"
        if not str(reading["route"]).strip():
            return False, "Invalid route"

        try:
            datetime.fromisoformat(str(reading["timestamp"]).replace("Z", "+00:00"))
            temperature = float(reading["temperature_c"])
            humidity = float(reading["humidity_percent"])
        except (ValueError, TypeError):
            return False, "Timestamp, temperature or humidity has an invalid format"

        if not -50 <= temperature <= 100:
            return False, "Temperature reading outside sensor range"
        if not 0 <= humidity <= 100:
            return False, "Humidity reading outside valid range"

        return True, "Reading validated successfully"
