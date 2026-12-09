from pathlib import Path
import pandas as pd

from src.analytics.processor import ColdChainDataProcessor
from src.database.db_manager import HerdLogixDatabase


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
    processor = ColdChainDataProcessor()
    cleaned = processor.clean(data)
    summary = processor.fleet_summary(cleaned)

    Path("data").mkdir(exist_ok=True)
    cleaned.to_csv("data/cleaned_readings.csv", index=False)
    summary.to_csv("data/fleet_performance.csv", index=False)

    print("\nFLEET PERFORMANCE")
    print(summary.to_string(index=False))
    print("\nSaved data/cleaned_readings.csv and data/fleet_performance.csv")


if __name__ == "__main__":
    main()
