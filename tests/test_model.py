import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from model import (  # noqa: E402
    check_area_capacity,
    combined_noi,
    citywide_summary,
    hotel_noi,
    hotel_revenue,
    load_inputs,
    pilot_summary,
    project_capex,
    required_pilot_area_sqft,
    return_on_cost,
)

INPUTS, _ = load_inputs()


class ModelTests(unittest.TestCase):
    def test_citywide_recalculation_matches_paper_scenario_not_forecast(self):
        result = citywide_summary(INPUTS)
        self.assertEqual(result["pods"], 179535)
        self.assertAlmostEqual(result["pods_per_home"], 30.35, places=2)
        self.assertAlmostEqual(result["roc"], 0.37, places=2)
        self.assertFalse(result["is_forecast"])

    def test_zero_occupancy_means_zero_hotel_revenue_and_noi(self):
        self.assertEqual(hotel_revenue(INPUTS, 132, 62, 0), 0)
        self.assertEqual(hotel_noi(INPUTS, 132, 62, 0), 0)

    def test_area_check_rejects_overallocation(self):
        required = required_pilot_area_sqft(INPUTS, 100, 132)
        self.assertTrue(check_area_capacity(required, required))
        with self.assertRaises(ValueError):
            check_area_capacity(required, required - 1)

    def test_pilot_uses_explicit_pod_count_not_citywide_ratio(self):
        result = pilot_summary(INPUTS)
        self.assertEqual(result["senior_units"], 100)
        self.assertEqual(result["pods"], 132)
        self.assertAlmostEqual(result["pilot_pods_per_home"], 1.32)
        self.assertGreater(result["citywide_pods_per_home"], 30)
        self.assertNotAlmostEqual(result["pilot_pods_per_home"], result["citywide_pods_per_home"])

    def test_base_case_operating_noi_and_break_even(self):
        result = pilot_summary(INPUTS)
        self.assertAlmostEqual(result["combined_noi_usd"], 310934.3, places=1)
        self.assertAlmostEqual(result["break_even_occupancy_at_paper_rate"], 0.626, places=3)
        self.assertGreaterEqual(combined_noi(INPUTS, 100, 132, 62, 0.775), 0)

    def test_capex_sensitivity_changes_roc_without_changing_noi(self):
        base_noi = combined_noi(INPUTS, 100, 132, 62, 0.775)
        low_roc = return_on_cost(base_noi, project_capex(INPUTS, 100, 132, 0.8))
        base_roc = return_on_cost(base_noi, project_capex(INPUTS, 100, 132, 1.0))
        high_roc = return_on_cost(base_noi, project_capex(INPUTS, 100, 132, 1.2))
        self.assertGreater(low_roc, base_roc)
        self.assertGreater(base_roc, high_roc)


if __name__ == "__main__":
    unittest.main()
