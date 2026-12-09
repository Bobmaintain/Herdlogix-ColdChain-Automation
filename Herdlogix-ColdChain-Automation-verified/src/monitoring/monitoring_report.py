import pandas as pd

from src.database.db_manager import HerdLogixDatabase
from src.monitoring.excursion import ExcursionAnalyzer
from src.monitoring.risk_engine import VehicleRiskEngine
from src.monitoring.alert_engine import ColdChainAlertEngine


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

    excursions = ExcursionAnalyzer(maximum_gap_minutes=5).analyse(data)
    risk = VehicleRiskEngine().classify(data)
    alerts = ColdChainAlertEngine().evaluate_latest_readings(data)

    if not excursions.empty:
        excursions.to_csv("data/temperature_excursions.csv", index=False)
    risk.to_csv("data/vehicle_risk_report.csv", index=False)

    print("\nTEMPERATURE EXCURSIONS")
    print(excursions.to_string(index=False) if not excursions.empty else "None detected")

    print("\nVEHICLE RISK CLASSIFICATION")
    print(risk.to_string(index=False) if not risk.empty else "No report")

    print("\nLATEST READING ALERTS")
    print("\n".join(alerts) if alerts else "No current alerts")
    print("\nSaved monitoring reports in data/ and alerts in logs/")


if __name__ == "__main__":
    main()
