import unittest
import pandas as pd

from src.prediction.temperature_forecast import TemperatureForecastEngine


class TestForecast(unittest.TestCase):
    def test_rising_temperature_projects_breach(self):
        times = pd.date_range(
            "2026-12-07T10:00:00Z", periods=4, freq="min"
        )
        data = pd.DataFrame({
            "truck_id": ["TRK-001"] * 4,
            "route_name": ["Test Route"] * 4,
            "timestamp": times,
            "temperature_c": [2.0, 2.8, 3.6, 4.4],
            "max_safe_temp": [4.0] * 4,
        })
        result = TemperatureForecastEngine(
            forecast_minutes=2, window_size=10, minimum_readings=3
        ).forecast(data)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["projected_status"], "CURRENT_BREACH")


if __name__ == "__main__":
    unittest.main()
