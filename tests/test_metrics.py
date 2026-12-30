import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "nanning_gas"))
from metrics import compute


def sample(day, gas, balance, time="23:00:00"):
    return {"time": f"{day} {time}", "gas": gas, "balance": balance}


class MetricsTest(unittest.TestCase):
    def test_daily_and_monthly_totals_across_year_boundary(self):
        result = compute([
            sample("2025-11-30", 100, 100),
            sample("2025-12-31", 140, 60),
            sample("2026-01-01", 141, 57),
            sample("2026-01-02", 142, 56, "08:00:00"),
            sample("2026-01-02", 143, 54),
        ], date(2026, 1, 2))

        self.assertEqual((result["today_gas"], result["today_cost"]), (2, 3))
        self.assertEqual((result["yesterday_gas"], result["yesterday_cost"]), (1, 3))
        self.assertEqual((result["month_gas"], result["month_cost"]), (3, 6))
        self.assertEqual((result["last_month_gas"], result["last_month_cost"]), (40, 40))

    def test_exact_average_can_span_missing_days(self):
        result = compute([
            sample("2026-03-01", 10, 30),
            sample("2026-03-08", 24, 23),
        ], date(2026, 3, 8))

        self.assertIsNone(result["today_gas"])
        self.assertIsNone(result["yesterday_gas"])
        self.assertIsNone(result["month_gas"])
        self.assertIsNone(result["avg30_gas"])
        self.assertEqual((result["avg7_gas"], result["avg7_cost"]), (2, 1))
        self.assertEqual(result["days_left"], 23)

    def test_month_to_date_uses_latest_reading_and_exact_averages_stay_empty(self):
        result = compute([
            sample("2026-02-28", 10, 30),
            sample("2026-03-07", 24, 23),
        ], date(2026, 3, 8))

        self.assertEqual((result["month_gas"], result["month_cost"]), (14, 7))
        self.assertIsNone(result["avg7_gas"])
        self.assertIsNone(result["avg7_cost"])

    def test_thirty_day_average_uses_calendar_days_in_leap_year(self):
        result = compute([
            sample("2024-02-29", 10, 70),
            sample("2024-03-30", 70, 10),
        ], date(2024, 3, 30))

        self.assertEqual((result["avg30_gas"], result["avg30_cost"]), (2, 2))
        self.assertEqual(result["days_left"], 5)

    def test_intra_day_topup_invalidates_cost_even_when_balance_ends_lower(self):
        result = compute([
            sample("2026-03-01", 18, 18),
            sample("2026-03-07", 20, 12),
            sample("2026-03-08", 21, 20, "12:00:00"),
            sample("2026-03-08", 23, 10),
        ], date(2026, 3, 8))

        self.assertEqual(result["today_gas"], 3)
        self.assertIsNone(result["today_cost"])
        self.assertIsNone(result["avg7_cost"])
        self.assertEqual(result["topup_amount"], 8)
        self.assertEqual(result["topup_time"], "2026-03-08 12:00:00")
        self.assertEqual(result["days_left"], 10)

    def test_reset_is_detected_with_intermediate_readings(self):
        result = compute([
            sample("2026-03-07", 10, 20),
            sample("2026-03-08", 0, 19, "12:00:00"),
            sample("2026-03-08", 11, 18),
        ], date(2026, 3, 8))

        self.assertIsNone(result["today_gas"])
        self.assertEqual(result["today_cost"], 2)
        self.assertIsNone(result["topup_amount"])

    def test_invalid_and_duplicate_samples_preserve_zero_deltas(self):
        result = compute([
            sample("2026-03-08", 10, 20),
            sample("2026-03-07", 10, 20),
            sample("2026-03-08", "nan", "inf"),
            sample("invalid", 5, 50),
            sample("2026-03-09", 50, 100),
        ], date(2026, 3, 8))

        self.assertEqual((result["today_gas"], result["today_cost"]), (0, 0))
        self.assertIsNone(result["days_left"])
        self.assertIsNone(result["topup_time"])

    def test_zero_balance_and_empty_history(self):
        self.assertEqual(compute([sample("2026-03-08", 10, 0)], date(2026, 3, 8))["days_left"], 0)
        self.assertTrue(all(value is None for value in compute([], date(2026, 3, 8)).values()))


if __name__ == "__main__":
    unittest.main()
