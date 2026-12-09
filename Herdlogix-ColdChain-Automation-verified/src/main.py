import argparse
import time
from datetime import datetime, timedelta, timezone

from src.database.db_manager import HerdLogixDatabase
from src.sensors.ingestion import SensorIngestionEngine
from src.sensors.sensor import ColdChainSensor


TRUCKS = [
    ("TRK-001", "Kuwait City", 4.0),
    ("TRK-002", "Al Ahmadi", 4.0),
    ("TRK-003", "Al Jahra", 4.0),
]


def main():
    parser = argparse.ArgumentParser(description="Run the HerdLogix sensor simulator.")
    parser.add_argument("--cycles", type=int, default=15)
    parser.add_argument("--interval", type=float, default=2.0)
    args = parser.parse_args()

    if args.cycles < 1 or args.interval < 0:
        parser.error("--cycles must be positive and --interval cannot be negative")

    print("=" * 58)
    print("HERDLOGIX COLD-CHAIN DATA INGESTION SYSTEM")
    print("=" * 58)

    database = HerdLogixDatabase()
    sensors = []

    for truck_id, route, safe_limit in TRUCKS:
        database.register_truck(truck_id, route, safe_limit)
        sensors.append(ColdChainSensor(truck_id, route))

    ingestion = SensorIngestionEngine(database=database)

    # Accelerated simulation clock: each cycle represents one simulated minute.
    simulation_start = datetime.now(timezone.utc)
    for cycle in range(1, args.cycles + 1):
        print(f"\n--- INGESTION CYCLE {cycle}/{args.cycles} ---")
        simulated_timestamp = (
            simulation_start + timedelta(minutes=cycle - 1)
        ).isoformat(timespec="microseconds")
        for sensor in sensors:
            reading = sensor.generate_reading()
            reading["timestamp"] = simulated_timestamp
            ingestion.ingest(reading)
        if cycle < args.cycles and args.interval:
            time.sleep(args.interval)

    print("\nINGESTION COMPLETED")
    print("Total database readings:", database.get_reading_count())


if __name__ == "__main__":
    main()
