import pandas as pd


class ExcursionAnalyzer:
    """Group consecutive above-limit observations into excursion episodes.

    Duration is measured between observed breach readings. It does not prove
    continuous exposure between transmissions.
    """

    def __init__(self, maximum_gap_minutes=5):
        self.maximum_gap_minutes = maximum_gap_minutes

    def analyse(self, data):
        if data.empty:
            return pd.DataFrame()

        df = data.copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
        df = df.dropna(subset=[
            "timestamp", "truck_id", "temperature_c", "max_safe_temp"
        ])
        df = df.sort_values(["truck_id", "timestamp"])
        episodes = []

        for truck_id, group in df.groupby("truck_id"):
            active = []

            def close_episode(readings, end_time):
                if not readings:
                    return
                part = pd.DataFrame(readings)
                first = part["timestamp"].iloc[0]
                last = part["timestamp"].iloc[-1]
                episodes.append({
                    "truck_id": truck_id,
                    "route": part["route_name"].iloc[0],
                    "start_time": first,
                    "last_breach_reading": last,
                    "end_time": end_time,
                    "observed_breach_span_minutes": round(
                        (last - first).total_seconds() / 60, 2
                    ),
                    "maximum_temperature": round(
                        float(part["temperature_c"].max()), 2
                    ),
                    "configured_limit": float(part["max_safe_temp"].iloc[0]),
                    "breach_readings": len(part),
                })

            for _, row in group.iterrows():
                reading = row.to_dict()
                if active:
                    gap = (
                        reading["timestamp"] - active[-1]["timestamp"]
                    ).total_seconds() / 60
                    if gap > self.maximum_gap_minutes:
                        close_episode(active, active[-1]["timestamp"])
                        active = []

                breached = reading["temperature_c"] > reading["max_safe_temp"]
                if breached:
                    active.append(reading)
                elif active:
                    close_episode(active, reading["timestamp"])
                    active = []

            if active:
                close_episode(active, active[-1]["timestamp"])

        return pd.DataFrame(episodes)
