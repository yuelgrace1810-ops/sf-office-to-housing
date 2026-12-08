"""Reproduce the 2025 DataSF office parcel screen with the baseline model."""
import argparse
import sqlite3
from json import load
from math import isfinite
from statistics import median
from urllib.parse import urlencode
from urllib.request import urlopen

from model import load_inputs
from optimize_homes import optimize

query = {
    "$select": "parcel_number,property_area",
    "$where": "closed_roll_year=2025 AND use_code='COMO'",
    "$order": "row_id",
    "$limit": 5000,
}


def fetch_rows():
    offset = 0
    while True:
        url = "https://data.sf.gov/resource/wv5m-vpq2.json?" + urlencode(
            {**query, "$offset": offset}
        )
        with urlopen(url, timeout=45) as response:
            rows = load(response)
        yield from rows
        if len(rows) < query["$limit"]:
            break
        offset += len(rows)

def positive_area(value):
    try:
        area = float(value)
    except (TypeError, ValueError):
        return None
    return area if isfinite(area) and area > 0 else None


def screen(rows):
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE office (parcel TEXT, area REAL)")
        db.executemany("INSERT INTO office VALUES (?, ?)", (
            (row.get("parcel_number") or None, positive_area(row.get("property_area")))
            for row in rows
        ))
        row_count, missing_ids = db.execute(
            "SELECT COUNT(*), COUNT(*) - COUNT(parcel) FROM office"
        ).fetchone()
        parcels = db.execute("""
            SELECT COUNT(DISTINCT area), MIN(area)
            FROM office WHERE parcel IS NOT NULL GROUP BY parcel
        """).fetchall()

    inputs, _ = load_inputs()
    results = []
    below_area = 0
    for area_count, area in parcels:
        if area_count != 1:
            continue
        row = dict(area_sqft=area, usable_share=.75, sqft_per_pod=80,
                   nightly_rate=62, occupancy=.775, fixed_opex=350000,
                   variable_opex=18)
        homes, _, _, _ = optimize(row, inputs)
        below_area += area * .75 < 100 * inputs.senior_unit_area_sqft
        results.append(homes)
    passes = sum(h >= 100 for h in results)
    return dict(rows=row_count, unique_parcels=len(parcels), missing_ids=missing_ids,
               missing_positive_area=sum(n == 0 for n, _ in parcels),
               conflicting_area=sum(n > 1 for n, _ in parcels),
               screened=len(results), below_housing_area=below_area,
               housing_area_passes_but_under_target=len(results)-below_area-passes,
               meets_target=passes, zero_homes=sum(h == 0 for h in results),
               median_homes=median(results) if results else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=argparse.FileType("r"), help="Optional saved DataSF JSON extract")
    args = parser.parse_args()
    print(screen(load(args.input) if args.input else fetch_rows()))
