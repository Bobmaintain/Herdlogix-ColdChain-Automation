import unittest

from src.sensors.validator import SensorValidator


class TestSensorValidator(unittest.TestCase):
    def setUp(self):
        self.validator = SensorValidator()
        self.reading = {
            "timestamp": "2026-12-07T10:00:00+00:00",
            "truck_id": "TRK-001",
            "route": "Kuwait City",
            "temperature_c": 3.5,
            "humidity_percent": 75,
        }

    def test_valid_reading(self):
        valid, _ = self.validator.validate(self.reading)
        self.assertTrue(valid)

    def test_missing_field_rejected(self):
        reading = dict(self.reading)
        del reading["truck_id"]
        valid, message = self.validator.validate(reading)
        self.assertFalse(valid)
        self.assertIn("Missing field", message)

    def test_out_of_range_humidity_rejected(self):
        reading = dict(self.reading, humidity_percent=120)
        valid, _ = self.validator.validate(reading)
        self.assertFalse(valid)


if __name__ == "__main__":
    unittest.main()
