import unittest
import pandas as pd
from src.monitoring.excursion import ExcursionAnalyzer

class TestExcursionAnalyzer(unittest.TestCase):
    def test_consecutive_breaches_form_one_episode(self):
        times = pd.date_range("2026-12-08T10:00:00Z", periods=4, freq="min")
        data = pd.DataFrame({
            "truck_id": ["TRK-1"] * 4, "route_name": ["Test"] * 4,
            "timestamp": times, "temperature_c": [3.0, 5.0, 5.5, 3.5],
            "max_safe_temp": [4.0] * 4,
        })
        result = ExcursionAnalyzer(maximum_gap_minutes=5).analyse(data)
        self.assertEqual(len(result), 1)
        self.assertEqual(int(result.iloc[0]["breach_readings"]), 2)
        self.assertEqual(float(result.iloc[0]["observed_breach_span_minutes"]), 1.0)

    def test_empty_input(self):
        self.assertTrue(ExcursionAnalyzer().analyse(pd.DataFrame()).empty)

if __name__ == "__main__":
    unittest.main()
