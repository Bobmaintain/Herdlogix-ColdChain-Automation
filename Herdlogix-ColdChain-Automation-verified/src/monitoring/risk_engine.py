import pandas as pd


class VehicleRiskEngine:
    """Transparent demonstration rules; not a certified safety rating."""

    def classify(self, data):
        if data.empty:
            return pd.DataFrame()

        results = []
        for truck_id, group in data.groupby("truck_id"):
            breaches = group[group["temperature_c"] > group["max_safe_temp"]]
            count = len(breaches)
            excess = (
                float((breaches["temperature_c"] - breaches["max_safe_temp"]).max())
                if count else 0.0
            )

            if excess >= 2.0:
                level = "CRITICAL"
            elif count >= 3:
                level = "HIGH"
            elif count:
                level = "MEDIUM"
            else:
                level = "LOW"

            results.append({
                "truck_id": truck_id,
                "total_readings": len(group),
                "excursion_count": count,
                "maximum_temperature": round(float(group["temperature_c"].max()), 2),
                "maximum_excess": round(excess, 2),
                "risk_level": level,
            })

        return pd.DataFrame(results)
