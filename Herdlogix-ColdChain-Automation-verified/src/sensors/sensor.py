import random
from datetime import datetime, timezone


class ColdChainSensor:
    """Simulates a refrigerated-truck temperature/humidity sensor."""

    def __init__(self, truck_id, route_name, rng=None):
        self.truck_id = truck_id
        self.route_name = route_name
        self.rng = rng or random.Random()

    def generate_reading(self):
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="microseconds"),
            "truck_id": self.truck_id,
            "route": self.route_name,
            "temperature_c": round(self.rng.uniform(1.5, 7.0), 2),
            "humidity_percent": round(self.rng.uniform(65.0, 90.0), 2),
        }
