import pandas as pd


class ColdChainDataProcessor:
    """Clean and summarise sensor observations without hiding excursions."""

    def clean(self, data):
        if data.empty:
            return data.copy()

        df = data.copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
        for column in ("temperature_c", "humidity_percent", "max_safe_temp"):
            if column in df.columns:
                df[column] = pd.to_numeric(df[column], errors="coerce")

        required = ["timestamp", "truck_id", "temperature_c", "humidity_percent"]
        df = df.dropna(subset=required)
        df = df.drop_duplicates(
            subset=["truck_id", "timestamp", "temperature_c", "humidity_percent"]
        )

        # Physical sensor plausibility checks only. A high but plausible
        # temperature remains in the dataset and is analysed as an excursion.
        df = df[df["temperature_c"].between(-50, 100)]
        df = df[df["humidity_percent"].between(0, 100)]
        return df.sort_values(["truck_id", "timestamp"]).reset_index(drop=True)

    def fleet_summary(self, data):
        if data.empty:
            return pd.DataFrame()

        summary = data.groupby(["truck_id", "route_name"], dropna=False).agg(
            total_readings=("temperature_c", "size"),
            average_temperature=("temperature_c", "mean"),
            maximum_temperature=("temperature_c", "max"),
            average_humidity=("humidity_percent", "mean"),
        ).reset_index()

        if "max_safe_temp" in data.columns:
            breaches = (
                data.assign(
                    is_excursion=data["temperature_c"] > data["max_safe_temp"]
                )
                .groupby("truck_id")["is_excursion"]
                .sum()
                .rename("excursion_count")
                .reset_index()
            )
            summary = summary.merge(breaches, on="truck_id", how="left")

        numeric = summary.select_dtypes(include="number").columns
        summary[numeric] = summary[numeric].round(2)
        return summary
