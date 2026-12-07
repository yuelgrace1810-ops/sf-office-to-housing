"""Screen a hypothetical senior housing and pod program at 995 Market Street."""
import csv
from itertools import product
from math import ceil, floor
from pathlib import Path

from model import load_inputs, senior_noi

ROOT = Path(__file__).resolve().parent


def capacity(area, share, housing_area, pod_area):
    remaining = area * share - housing_area
    return None if remaining < 0 else floor(remaining / pod_area)


def minimum_pods(deficit, fixed, rate, variable, occupancy, days):
    annual_margin = (rate - variable) * occupancy * days
    if deficit + fixed <= 0:
        return 0
    return ceil((deficit + fixed) / annual_margin) if annual_margin > 0 else None


def run():
    with (ROOT / "building_case_inputs.csv").open() as source:
        values = {row["key"]: tuple(map(float, row["value"].split("|")))
                  for row in csv.DictReader(source)}
    inputs, _ = load_inputs()
    homes = inputs.pilot_senior_units
    housing_area = homes * inputs.senior_unit_area_sqft
    deficit = -senior_noi(inputs, homes)
    rows = []
    for scope in ("filed_scope", "whole_building"):
        area, = values[scope]
        keys = ("usable_shares", "area_per_pod", "prices", "occupancies",
                "fixed_opex", "variable_opex")
        for share, pod_area, rate, occupancy, fixed, variable in product(*(values[k] for k in keys)):
            maximum = capacity(area, share, housing_area, pod_area)
            minimum = minimum_pods(deficit, fixed, rate, variable, occupancy, inputs.days_per_year)
            status = "housing_area_shortfall" if maximum is None else (
                "overlap" if minimum is not None and minimum <= maximum else "no_overlap"
            )
            rows.append(dict(scope=scope, area_sqft=area, usable_share=share,
                             sqft_per_pod=pod_area, nightly_rate=rate, occupancy=occupancy,
                             fixed_opex=fixed, variable_opex=variable, max_pods=maximum,
                             min_pods=minimum, status=status))
    with (ROOT / "building_case_results.csv").open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    from collections import Counter
    rows = run()
    print(Counter((row["scope"], row["status"]) for row in rows))
    for row in rows:
        if tuple(row[k] for k in ("usable_share", "sqft_per_pod", "nightly_rate",
                                   "occupancy", "fixed_opex", "variable_opex")) == (
                .75, 80, 62, .775, 350000, 18):
            print(row)
