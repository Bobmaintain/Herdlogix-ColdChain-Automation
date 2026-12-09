from datetime import datetime, timezone


class DairyLogisticsTruck:
    """Basic domain model for a refrigerated delivery vehicle."""

    def __init__(self, truck_id, route_name, initial_temp, max_safe_temp=4.0):
        self.truck_id = truck_id
        self.route_name = route_name
        self.milk_temperature = float(initial_temp)
        self.max_safe_temp = float(max_safe_temp)
        self.is_at_risk = self.milk_temperature > self.max_safe_temp

    def update_temperature(self, new_temperature):
        self.milk_temperature = float(new_temperature)
        self.is_at_risk = self.milk_temperature > self.max_safe_temp

    def get_status(self):
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "truck_id": self.truck_id,
            "route": self.route_name,
            "temperature": self.milk_temperature,
            "status": "CRITICAL" if self.is_at_risk else "NORMAL",
        }
