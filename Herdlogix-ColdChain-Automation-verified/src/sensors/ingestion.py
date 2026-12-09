import csv
from pathlib import Path

from src.database.db_manager import HerdLogixDatabase
from src.sensors.validator import SensorValidator


class SensorIngestionEngine:
    """Validate readings, persist them to SQLite, and append a CSV copy."""

    FIELDS = [
        "timestamp", "truck_id", "route",
        "temperature_c", "humidity_percent",
    ]

    def __init__(self, output_file="data/sensor_readings.csv", database=None):
        self.output_file = Path(output_file)
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.validator = SensorValidator()
        self.database = database or HerdLogixDatabase()

    def ingest(self, reading):
        valid, message = self.validator.validate(reading)
        if not valid:
            print(f"[REJECTED] {message}")
            return False

        # SQLite is the primary store. CSV is a convenient export copy.
        try:
            self.database.save_reading(reading)
        except (KeyError, ValueError, OSError) as error:
            print(f"[DATABASE ERROR] {error}")
            return False
        except Exception as error:
            print(f"[DATABASE ERROR] {error}")
            return False

        try:
            has_content = self.output_file.exists() and self.output_file.stat().st_size > 0
            with self.output_file.open("a", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=self.FIELDS)
                if not has_content:
                    writer.writeheader()
                writer.writerow({key: reading[key] for key in self.FIELDS})
        except OSError as error:
            print(f"[CSV EXPORT WARNING] Reading is in SQLite, but CSV export failed: {error}")
            return True

        print(
            f"[SAVED] {reading['truck_id']} | "
            f"{float(reading['temperature_c']):.2f}°C | "
            f"{float(reading['humidity_percent']):.2f}%"
        )
        return True
