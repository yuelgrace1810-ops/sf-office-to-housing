"""Reproduce the 2025 DataSF office parcel screen with the baseline model."""
from collections import defaultdict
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


def main():
    parcels = defaultdict(set)
    row_count = missing_ids = 0
    offset = 0
    while True:
        url = "https://data.sf.gov/resource/wv5m-vpq2.json?" + urlencode(
            {**query, "$offset": offset}
        )
        with urlopen(url, timeout=45) as response:
            rows = load(response)
        row_count += len(rows)
        for row in rows:
            parcel = row.get("parcel_number")
            if not parcel:
                missing_ids += 1
                continue
            areas = parcels[parcel]
            try:
                area = float(row.get("property_area"))
            except (ValueError, TypeError):
                continue
            if isfinite(area) and area > 0:
                areas.add(area)
        if len(rows) < query["$limit"]:
            break
        offset += len(rows)

    inputs, _ = load_inputs()
    results = []
    below_area = 0
    for areas in parcels.values():
        if len(areas) != 1:
            continue
        area, = areas
        row = dict(area_sqft=area, usable_share=.75, sqft_per_pod=80,
                   nightly_rate=62, occupancy=.775, fixed_opex=350000,
                   variable_opex=18)
        homes, _, _, _ = optimize(row, inputs)
        below_area += area * .75 < 100 * inputs.senior_unit_area_sqft
        results.append(homes)
    passes = sum(h >= 100 for h in results)
    print(dict(rows=row_count, unique_parcels=len(parcels), missing_ids=missing_ids,
               missing_positive_area=sum(not a for a in parcels.values()),
               conflicting_area=sum(len(a) > 1 for a in parcels.values()),
               screened=len(results), below_housing_area=below_area,
               housing_area_passes_but_under_target=len(results)-below_area-passes,
               meets_target=passes, zero_homes=sum(h == 0 for h in results),
               median_homes=median(results) if results else None))


if __name__ == "__main__":
    main()
