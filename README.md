# San Francisco Office-to-Housing Feasibility

Could revenue from a capsule hotel help cover the operating costs of affordable senior housing in a converted San Francisco office building?

I developed the proposal in a paper I wrote over three weeks for the 2025 AMATYC Student Research League (SRL), a student mathematics research competition. The paper explored whether hotel revenue could help keep rents affordable for older adults in poverty. I later rebuilt the model in Python, tested how its assumptions change the result, and applied it to publicly reported office property areas.

[Read the original 2025 AMATYC SRL paper](amatyc-srl-2025-paper.pdf)

## 1. Rebuild the original model

The paper proposed a pilot with **100 senior homes and 132 capsule pods**. The [notebook](analysis.ipynb) reproduces both the citywide calculation and the pilot as separate scenarios. The citywide calculation implies about 30.35 pods per home, while the proposed pilot specifies 1.32. The Python reproduction yields a 36.94% citywide return on cost, which rounds to the paper’s 37% under its assumptions.

At $62 per night, 77.5% occupancy, and hotel operating expenses equal to 30% of revenue, the pilot produces about **$311,000 in annual net operating income (NOI)**. At that room rate, the modeled operating break-even occupancy is **62.6%**. Estimated pilot capital cost is about $49.57 million, giving a modeled return on cost of about 0.63%.

The paper reproduction uses hotel operating expenses as a percentage of revenue. The building and parcel screens use annual fixed costs plus a per-occupied-night expense.

### Stress test operating and capital assumptions

Run **python3 stress.py** from the project directory to regenerate both CSV tables.

- **operating_stress.csv** uses the paper's 30% hotel operating expense share (p. 10) and illustrative shares of 40% and 50%. At the paper's $62/night and 77.5% occupancy (p. 9), modeled annual NOI falls from +$310,934 to +$79,429 and then −$152,076. At $50 with 50% operating expenses, even full occupancy leaves an operating deficit.
- **capital_stress.csv** varies housing conversion ($47.25M), per-pod setup ($2.178M), and fixed hotel startup ($142,500) independently by ±20%. Base costs come from pp. 6 and 9. Housing conversion has the largest effect at that stress size, moving modeled ROC between 0.527% and 0.775%. Annual NOI stays at $310,934 in this table.
- The original heatmap uses the paper's 30% expense share. The notebook shows the other expense cases next to the baseline. Rates of $50 and $75, expense shares of 40% and 50%, and the capital cost changes are illustrative. At 25.85 sq ft of footprint per pod, the pilot requires at least 63,412 sq ft of programmed area. Building capacity and shared space requirements remain unknown.

## 2. Apply the model to 995 Market Street

[SF Planning’s 2025 Housing Inventory](https://sfplanning.org/sites/default/files/resources/2026-04/2025_Housing_Inventory.pdf#page=76) lists about 90,000 sq ft for the existing building and about 40,400 sq ft in the filed conversion scope. The filing proposes 11 homes. I used the two published areas to screen a hypothetical senior housing and capsule hotel program.

The building model deducts housing space from usable area and allocates the remainder to pods, including their share of hotel support space. It estimates the minimum pods needed to cover the housing shortfall and fixed hotel expenses, accounting for variable expenses per occupied pod-night. The optimizer finds the maximum whole number of homes that satisfies both constraints.

![Housing and pod trade-off at 995 Market Street](housing_tradeoff.svg)

| Baseline area scope | Maximum homes | Pods needed at that maximum | Pods that fit |
|---|---:|---:|---:|
| Filed conversion area | 40 | 71 | 78 |
| Hypothetical whole building | 95 | 129 | 131 |

At the original target of 100 homes, the whole-building baseline fits 93 pods and needs 134 to break even. The full grid contains 1,458 scenario combinations across both area scopes. See the [building inputs](building_case_inputs.csv) and [optimization results](optimized_housing.csv).

## 3. Screen office parcels across San Francisco

I applied the same baseline constraints to office parcels in the FY 2025–26 DataSF tax roll.

| Screening step | Parcels |
|---|---:|
| Commercial office parcels in the extract | 1,818 |
| Excluded for missing or nonpositive area | 277 |
| Screened with positive reported area | 1,541 |
| Fell short on area for 100 homes alone | 1,261 |
| Had room for 100 homes but too few pods to break even | 25 |
| Met both modeled thresholds | **255** |

The screening script uses SQLite to group records by parcel and detect missing or conflicting areas, then applies the Python model. See the [DataSF results and assumptions](DataSF-results.md) and the [screening script](datasf_screen.py).

## Reproduce the analysis

The command-line scripts use Python 3.10+ and the standard library. The DataSF script needs network access. Open [analysis.ipynb](analysis.ipynb) in Jupyter for the original model walkthrough.

| Command | Output |
|---|---|
| `python3 generate_artifacts.py` | Original pilot operating break-even chart |
| `python3 stress.py` | Pilot operating and capital stress tables |
| `python3 optimize_homes.py` | Building case scenarios and maximum housing counts |
| `python3 datasf_screen.py` | Office parcel screening summary |
| `python3 -m unittest discover -s tests -v` | Original model checks |

## Scope and limitations

The building and parcel screens use a baseline of 75% usable area, 600 sq ft per home, 80 sq ft per pod including shared hotel space, $62 per night, 77.5% occupancy, $350,000 annual fixed hotel expenses, and $18 per occupied pod-night. The [original model inputs](inputs.csv) record paper page references and mark analyst assumptions.

Tax parcels can represent only part of a building. The screen is a starting point for researching vacancy, usable floor layouts, and conversion eligibility. Annual operating break-even leaves financing and capital recovery outside the screen.
