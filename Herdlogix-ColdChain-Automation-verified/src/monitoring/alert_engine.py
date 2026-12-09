import logging
from pathlib import Path


class ColdChainAlertEngine:
    """Log an alert for each truck whose latest reading exceeds its limit."""

    def __init__(self, log_file="logs/herdlogix_alerts.log"):
        path = Path(log_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger("HerdLogixAlerts")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False

        # Avoid adding duplicate handlers when this class is instantiated again.
        if not any(getattr(h, "_herdlogix_handler", False)
                   for h in self.logger.handlers):
            handler = logging.FileHandler(path, encoding="utf-8")
            handler._herdlogix_handler = True
            handler.setFormatter(logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s"
            ))
            self.logger.addHandler(handler)

    def evaluate_latest_readings(self, data):
        if data.empty:
            return []

        latest = (
            data.sort_values("timestamp")
            .groupby("truck_id", as_index=False)
            .tail(1)
        )
        alerts = []

        for _, row in latest.iterrows():
            temp = float(row["temperature_c"])
            limit = float(row["max_safe_temp"])
            if temp > limit:
                excess = temp - limit
                level = "CRITICAL" if excess >= 2.0 else "WARNING"
                message = (
                    f"{level} | {row['truck_id']} | "
                    f"{temp:.2f}°C | configured limit {limit:.2f}°C"
                )
                alerts.append(message)
                self.logger.warning(message)

        return alerts
