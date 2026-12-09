import pandas as pd


class TemperatureFeatureEngineer:
    """Select and prepare the most recent observations for each vehicle."""

    def prepare(self, data, window_size=10):
        if data.empty:
            return pd.DataFrame()

        df = data.copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
        for column in ("temperature_c", "max_safe_temp"):
            df[column] = pd.to_numeric(df[column], errors="coerce")

        df = df.dropna(subset=[
            "timestamp", "truck_id", "temperature_c", "max_safe_temp"
        ])
        df = df.sort_values(["truck_id", "timestamp"])

        groups = [
            group.tail(window_size).copy()
            for _, group in df.groupby("truck_id")
        ]
        return pd.concat(groups, ignore_index=True) if groups else pd.DataFrame()
