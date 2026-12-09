import sqlite3
from pathlib import Path
from contextlib import contextmanager


class HerdLogixDatabase:
    """SQLite persistence layer for trucks and sensor readings."""

    def __init__(self, database_file="data/herdlogix.db"):
        self.database_file = Path(database_file)
        self.database_file.parent.mkdir(parents=True, exist_ok=True)
        self.create_tables()

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.database_file)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def create_tables(self):
        with self.connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS trucks (
                    truck_id TEXT PRIMARY KEY,
                    route_name TEXT NOT NULL,
                    max_safe_temp REAL NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS sensor_readings (
                    reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    truck_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    temperature_c REAL NOT NULL,
                    humidity_percent REAL NOT NULL,
                    FOREIGN KEY (truck_id) REFERENCES trucks(truck_id)
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_sensor_truck_timestamp
                ON sensor_readings(truck_id, timestamp)
            """)

    def register_truck(self, truck_id, route_name, max_safe_temp=4.0):
        with self.connect() as connection:
            connection.execute("""
                INSERT INTO trucks (truck_id, route_name, max_safe_temp)
                VALUES (?, ?, ?)
                ON CONFLICT(truck_id) DO UPDATE SET
                    route_name = excluded.route_name,
                    max_safe_temp = excluded.max_safe_temp
            """, (truck_id, route_name, float(max_safe_temp)))

    def save_reading(self, reading):
        with self.connect() as connection:
            connection.execute("""
                INSERT INTO sensor_readings
                    (truck_id, timestamp, temperature_c, humidity_percent)
                VALUES (?, ?, ?, ?)
            """, (
                reading["truck_id"], reading["timestamp"],
                float(reading["temperature_c"]),
                float(reading["humidity_percent"]),
            ))

    def get_all_readings(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT * FROM sensor_readings ORDER BY timestamp DESC, reading_id DESC
            """).fetchall()
            return [dict(row) for row in rows]

    def get_reading_count(self):
        with self.connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS total FROM sensor_readings"
            ).fetchone()
            return row["total"]

    def get_temperature_excursions(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT s.truck_id, t.route_name, s.timestamp,
                       s.temperature_c, t.max_safe_temp
                FROM sensor_readings s
                JOIN trucks t ON t.truck_id = s.truck_id
                WHERE s.temperature_c > t.max_safe_temp
                ORDER BY s.timestamp DESC
            """).fetchall()
            return [dict(row) for row in rows]

    def get_fleet_summary(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT t.truck_id, t.route_name,
                       COUNT(s.reading_id) AS total_readings,
                       ROUND(AVG(s.temperature_c), 2) AS average_temperature,
                       ROUND(MAX(s.temperature_c), 2) AS maximum_temperature,
                       SUM(CASE WHEN s.temperature_c > t.max_safe_temp
                           THEN 1 ELSE 0 END) AS excursion_count
                FROM trucks t
                LEFT JOIN sensor_readings s ON s.truck_id = t.truck_id
                GROUP BY t.truck_id, t.route_name
                ORDER BY t.truck_id
            """).fetchall()
            return [dict(row) for row in rows]
