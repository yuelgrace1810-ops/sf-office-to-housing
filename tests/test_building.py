"""Checks for the 995 Market St optimizer, the stress tables, and the committed result files."""
import csv
import unittest
from pathlib import Path

from building_case import capacity, minimum_pods
from model import load_inputs
from optimize_homes import optimize
from stress import analyze

ROOT = Path(__file__).resolve().parent.parent
BASELINE = dict(usable_share=0.75, sqft_per_pod=80, nightly_rate=62, occupancy=0.775,
                fixed_opex=350_000, variable_opex=18)


class BuildingCase(unittest.TestCase):
    def setUp(self):
        self.inputs, _ = load_inputs()

    def test_capacity_and_minimum_pods_for_100_homes_whole_building(self):
        self.assertEqual(capacity(90_000, 0.75, 100 * 600, 80), 93)          # pods that fit
        deficit = 100 * (17_608 - 376 * 12)
        self.assertEqual(minimum_pods(deficit, 350_000, 62, 18, 0.775, 365), 134)  # pods needed

    def test_optimizer_baseline_matches_readme(self):
        whole = optimize({**BASELINE, "area_sqft": 90_000}, self.inputs)
        filed = optimize({**BASELINE, "area_sqft": 40_400}, self.inputs)
        self.assertEqual(whole[:3], (95, 129, 131))   # homes, pods needed, pods that fit
        self.assertEqual(filed[:3], (40, 71, 78))

    def test_optimum_never_exceeds_housing_only_ceiling_and_is_feasible(self):
        for area in (20_000, 40_400, 90_000, 150_000):
            homes, min_pods, max_pods, ceiling = optimize({**BASELINE, "area_sqft": area}, self.inputs)
            self.assertLessEqual(homes, ceiling)
            if homes:
                self.assertLessEqual(min_pods, max_pods)

    def test_more_area_never_reduces_max_homes(self):
        results = [optimize({**BASELINE, "area_sqft": a}, self.inputs)[0]
                   for a in (40_400, 60_000, 90_000, 120_000)]
        self.assertEqual(results, sorted(results))


class StressTables(unittest.TestCase):
    def test_operating_and_capital_tables(self):
        operating, capital = analyze()
        self.assertEqual((len(operating), len(capital)), (9, 9))
        noi = {(r["hotel_opex_share"], r["nightly_rate_usd"]): r["noi_at_paper_occupancy_usd"]
               for r in operating}
        self.assertAlmostEqual(noi[(0.3, 62.0)], 310_934.3, delta=0.5)
        self.assertAlmostEqual(noi[(0.4, 62.0)], 79_429.4, delta=0.5)
        self.assertAlmostEqual(noi[(0.5, 62.0)], -152_075.5, delta=0.5)
        housing = {r["multiplier"]: r["roc"] for r in capital if r["component"] == "housing_conversion"}
        self.assertAlmostEqual(housing[0.8], 0.00775, places=5)
        self.assertAlmostEqual(housing[1.2], 0.00527, places=5)


class CommittedResultFiles(unittest.TestCase):
    """Guards the numbers quoted in README.md against the committed CSVs."""

    def test_optimized_grid_summary(self):
        with (ROOT / "optimized_housing.csv").open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1458)
        for scope, low, high in (("filed_scope", 20, 52), ("whole_building", 59, 119)):
            homes = [int(r["max_homes"]) for r in rows if r["scope"] == scope]
            self.assertEqual((min(homes), max(homes)), (low, high))


if __name__ == "__main__":
    unittest.main()
