"""Checks that model.py reproduces the figures in the 2025 AMATYC SRL paper.

Run from the project root:  python3 -m unittest discover -s tests -v
"""
import unittest

from model import (
    break_even_occupancy, check_area_capacity, citywide_summary, combined_noi,
    hotel_revenue, load_inputs, pilot_summary, project_capex, required_pilot_area_sqft,
    return_on_cost, senior_noi,
)


class CitywideReproducesPaper(unittest.TestCase):
    def setUp(self):
        self.inputs, _ = load_inputs()
        self.city = citywide_summary(self.inputs)

    def test_pod_count_matches_paper_p9(self):
        self.assertEqual(self.city["pods"], 179_535)

    def test_senior_housing_alone_loses_money_paper_p7(self):
        self.assertAlmostEqual(self.city["senior_noi_usd"], -77_462_840, delta=1)
        capex = self.inputs.city_senior_units * self.inputs.senior_conversion_cost_per_unit_usd
        self.assertAlmostEqual(capex, 2_794_837_500, delta=1)
        self.assertAlmostEqual(return_on_cost(self.city["senior_noi_usd"], capex), -0.0277, places=4)

    def test_hotel_figures_match_paper_p9_p10(self):
        revenue = hotel_revenue(self.inputs, self.city["pods"], 62, 0.775)
        self.assertAlmostEqual(revenue, 3_148_729_714, delta=5)
        self.assertAlmostEqual(self.city["hotel_noi_usd"], 2_204_110_800, delta=5)

    def test_combined_roc_is_37_percent_paper_p11(self):
        self.assertAlmostEqual(self.city["roc"], 0.3694, places=4)
        self.assertEqual(round(self.city["roc"], 2), 0.37)
        self.assertAlmostEqual(self.city["capex_usd"], 5_757_307_500, delta=1)


class PilotIsNotTheCitywideRatio(unittest.TestCase):
    def setUp(self):
        self.inputs, _ = load_inputs()
        self.pilot = pilot_summary(self.inputs)

    def test_pilot_uses_the_explicit_132_pods(self):
        self.assertEqual((self.pilot["senior_units"], self.pilot["pods"]), (100, 132))

    def test_pod_ratios_differ_by_about_23x(self):
        self.assertAlmostEqual(self.pilot["pilot_pods_per_home"], 1.32, places=2)
        self.assertAlmostEqual(self.pilot["citywide_pods_per_home"], 30.35, places=2)

    def test_pilot_economics(self):
        self.assertAlmostEqual(self.pilot["combined_noi_usd"], 310_934.3, delta=0.5)
        self.assertAlmostEqual(self.pilot["capex_usd"], 49_570_500, delta=1)
        self.assertAlmostEqual(self.pilot["roc"], 0.0063, places=4)
        self.assertAlmostEqual(self.pilot["break_even_occupancy_at_paper_rate"], 0.6263, places=4)
        self.assertAlmostEqual(self.pilot["required_area_net_footprint_sqft"], 63_412, delta=1)

    def test_noi_is_zero_at_break_even_occupancy(self):
        occ = break_even_occupancy(self.inputs, 100, 132, 62)
        self.assertAlmostEqual(combined_noi(self.inputs, 100, 132, 62, occ), 0, delta=0.01)


class InputValidation(unittest.TestCase):
    def setUp(self):
        self.inputs, _ = load_inputs()

    def test_bad_scenarios_raise(self):
        with self.assertRaises(ValueError):
            hotel_revenue(self.inputs, 10, 62, 1.5)        # occupancy above 100%
        with self.assertRaises(ValueError):
            hotel_revenue(self.inputs, 10, -1, 0.5)        # negative price
        with self.assertRaises(ValueError):
            senior_noi(self.inputs, -5)                    # negative units
        with self.assertRaises(ValueError):
            return_on_cost(1000, 0)                        # zero capex
        with self.assertRaises(ValueError):
            project_capex(self.inputs, 10, 10, cost_multiplier=-1)
        with self.assertRaises(ValueError):
            required_pilot_area_sqft(self.inputs, 10, 10, pod_gross_area_multiplier=0.5)

    def test_area_capacity_check(self):
        self.assertTrue(check_area_capacity(100, 100))
        with self.assertRaises(ValueError):
            check_area_capacity(101, 100)


if __name__ == "__main__":
    unittest.main()
