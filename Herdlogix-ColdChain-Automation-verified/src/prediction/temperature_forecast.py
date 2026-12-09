import numpy as np
import pandas as pd

from src.prediction.feature_engineering import TemperatureFeatureEngineer


class TemperatureForecastEngine:
    """Five-minute linear trend baseline; not a trained ML model."""

    def __init__(self, forecast_minutes=5, window_size=10, minimum_readings=3):
        self.forecast_minutes = forecast_minutes
        self.window_size = window_size
        self.minimum_readings = minimum_readings
        self.feature_engineer = TemperatureFeatureEngineer()

    def forecast(self, data):
        recent = self.feature_engineer.prepare(data, self.window_size)
        if recent.empty:
            return pd.DataFrame()

        results = []
        for truck_id, group in recent.groupby("truck_id"):
            group = group.sort_values("timestamp").copy()
            if len(group) < self.minimum_readings:
                continue

            elapsed = (
                group["timestamp"] - group["timestamp"].iloc[0]
            ).dt.total_seconds().to_numpy() / 60.0

            temperatures = group["temperature_c"].to_numpy(dtype=float)
            if len(np.unique(elapsed)) < 2:
                continue

            slope, intercept = np.polyfit(elapsed, temperatures, 1)
            latest_elapsed = float(elapsed[-1])
            current_temp = float(temperatures[-1])
            limit = float(group["max_safe_temp"].iloc[-1])
            projected = float(
                slope * (latest_elapsed + self.forecast_minutes) + intercept
            )

            if current_temp > limit:
                status = "CURRENT_BREACH"
            elif projected > limit:
                status = "PROJECTED_BREACH"
            elif slope > 0.05:
                status = "RISING_BUT_BELOW_LIMIT"
            else:
                status = "STABLE_OR_FALLING"

            results.append({
                "truck_id": truck_id,
                "route": group["route_name"].iloc[-1]
                    if "route_name" in group.columns else "",
                "latest_reading_time": group["timestamp"].iloc[-1],
                "current_temperature": round(current_temp, 2),
                "safe_temperature_limit": round(limit, 2),
                "temperature_change_per_minute": round(float(slope), 4),
                "forecast_minutes": self.forecast_minutes,
                "projected_temperature": round(projected, 2),
                "projected_status": status,
            })

        return pd.DataFrame(results)
