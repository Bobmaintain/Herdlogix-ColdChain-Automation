import tempfile
import unittest
from pathlib import Path

from src.database.db_manager import HerdLogixDatabase


class TestDatabase(unittest.TestCase):
    def test_register_and_save_reading(self):
        with tempfile.TemporaryDirectory() as folder:
            db = HerdLogixDatabase(Path(folder) / "test.db")
            db.register_truck("TRK-T", "Test Route", 4.0)
            db.save_reading({
                "truck_id": "TRK-T",
                "timestamp": "2026-12-07T10:00:00+00:00",
                "temperature_c": 3.2,
                "humidity_percent": 70,
            })
            self.assertEqual(db.get_reading_count(), 1)
            self.assertEqual(db.get_all_readings()[0]["truck_id"], "TRK-T")


if __name__ == "__main__":
    unittest.main()
