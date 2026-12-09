import unittest
import pandas as pd
from src.analytics.processor import ColdChainDataProcessor

class TestAnalytics(unittest.TestCase):
    def test_clean_keeps_plausible_excursion(self):
        data = pd.DataFrame([{
            "timestamp": "2026-12-08T10:00:00Z", "truck_id": "TRK-1",
            "route_name": "Test", "temperature_c": 7.0,
            "humidity_percent": 70.0, "max_safe_temp": 4.0,
        }])
        cleaned = ColdChainDataProcessor().clean(data)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.iloc[0]["temperature_c"], 7.0)

    def test_fleet_summary_counts_excursions(self):
        data = pd.DataFrame([
            {"truck_id": "TRK-1", "route_name": "Test", "temperature_c": 3.0,
             "humidity_percent": 70.0, "max_safe_temp": 4.0},
            {"truck_id": "TRK-1", "route_name": "Test", "temperature_c": 5.0,
             "humidity_percent": 72.0, "max_safe_temp": 4.0},
        ])
        result = ColdChainDataProcessor().fleet_summary(data)
        self.assertEqual(int(result.iloc[0]["excursion_count"]), 1)

if __name__ == "__main__":
    unittest.main()
