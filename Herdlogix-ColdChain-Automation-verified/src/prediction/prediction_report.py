import pandas as pd

from src.database.db_manager import HerdLogixDatabase
from src.prediction.temperature_forecast import TemperatureForecastEngine


def main():
    database = HerdLogixDatabase()
    records = database.get_all_readings()
    if not records:
        print("No readings found. Run `python -m src.main` first.")
        return

    readings = pd.DataFrame(records)
    with database.connect() as connection:
        trucks = pd.read_sql_query("SELECT * FROM trucks", connection)
    data = readings.merge(trucks, on="truck_id", how="left")

    engine = TemperatureForecastEngine(
        forecast_minutes=5,
        window_size=10,
        minimum_readings=3,
    )
    forecasts = engine.forecast(data)

    if forecasts.empty:
        print("Not enough distinct recent readings to generate forecasts.")
        return

    forecasts.to_csv("data/temperature_forecasts.csv", index=False)
    print("\nFIVE-MINUTE TEMPERATURE FORECAST")
    print(forecasts.to_string(index=False))
    print("\nSaved data/temperature_forecasts.csv")


if __name__ == "__main__":
    main()
