# DataSF office parcel screen

Source: [DataSF historical secured property tax roll](https://data.sf.gov/d/wv5m-vpq2).
Filter: roll year 2025 (FY 2025–26), use code COMO (Commercial Office).
Each distinct parcel contributes one positive reported property area. Missing or nonpositive areas and conflicting positive areas are excluded.

| Stage | Parcels |
|---|---:|
| Office records and distinct parcels | 1,818 |
| Excluded for missing or nonpositive area | 277 |
| Screened | 1,541 |
| Below space needed for 100 homes alone | 1,261 |
| Fits 100 homes but lacks space for break-even hotel capacity | 25 |
| Meets both modeled thresholds | 255 |

Median modeled capacity is 8 homes among screened parcels, counting 460 parcels with zero feasible homes.
The baseline assumes 75% usable area, 600 sq ft per home, 80 sq ft per pod, $62 per night, 77.5% occupancy, $350,000 annual hotel fixed expenses, and $18 per sold pod-night. Tax parcels can represent only part of a building. The screen does not establish vacancy, access to floor area, legal conversion eligibility, or capital recovery.

The figures were computed from the live JSON extract using the same baseline and integer area/NOI constraints as the building case. To reproduce in Python with network access, run `python3 datasf_screen.py` from the project directory.
