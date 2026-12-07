"""Maximize whole housing units subject to area and annual NOI constraints."""
import csv
from math import floor

from building_case import ROOT, capacity, minimum_pods, run
from model import load_inputs, senior_noi


def optimize(row, inputs):
    area = row["area_sqft"] * row["usable_share"]
    size = inputs.senior_unit_area_sqft
    area_ceiling = floor(area / size)
    for homes in range(area_ceiling, 0, -1):
        max_pods = capacity(row["area_sqft"], row["usable_share"],
                            homes * size, row["sqft_per_pod"])
        min_pods = minimum_pods(-senior_noi(inputs, homes), row["fixed_opex"],
                                row["nightly_rate"], row["variable_opex"],
                                row["occupancy"], inputs.days_per_year)
        if min_pods is not None and min_pods <= max_pods:
            return homes, min_pods, max_pods, area_ceiling
    return 0, None, None, area_ceiling


def main():
    inputs, _ = load_inputs()
    results = []
    for row in run():
        homes, minimum, maximum, ceiling = optimize(row, inputs)
        assumptions = {key: value for key, value in row.items()
                       if key not in ("min_pods", "max_pods", "status")}
        results.append(dict(**assumptions, housing_only_ceiling=ceiling,
                            max_homes=homes, min_pods_at_max_homes=minimum,
                            max_pods_at_max_homes=maximum,
                            shortfall_to_100=max(0, inputs.pilot_senior_units - homes)))
    with (ROOT / "optimized_housing.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    for scope in ("filed_scope", "whole_building"):
        subset = [row for row in results if row["scope"] == scope]
        print(scope, "range", min(r["max_homes"] for r in subset),
              max(r["max_homes"] for r in subset),
              "reach target", sum(r["max_homes"] >= inputs.pilot_senior_units for r in subset))
        print(next(r for r in subset if tuple(r[k] for k in (
            "usable_share", "sqft_per_pod", "nightly_rate", "occupancy",
            "fixed_opex", "variable_opex")) == (.75, 80, 62, .775, 350000, 18)))


if __name__ == "__main__":
    main()
