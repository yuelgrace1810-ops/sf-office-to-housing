# San Francisco Office-to-Housing Feasibility

A Python scenario model that screens how many senior homes a hypothetical capsule hotel could support at 995 Market Street, subject to floor area and nonnegative annual operating income.

![Housing and pod trade-off at 995 Market Street](housing_tradeoff.svg)

| Baseline, assuming the whole building is available | Pods that fit | Pods needed |
|---|---:|---:|
| 95 homes (modeled maximum) | 131 | 129 |
| 96 homes | 123 | 130 |
| 100 homes (original target) | 93 | 134 |

The project evaluates 1,458 modeled combinations across two area scopes for one building. SF Planning supplies the area figures. Layout efficiency and hotel operating costs are scenario assumptions.

**Reproduce:** Run `python3 optimize_homes.py` from this directory with Python 3.10+. See [scenario results](optimized_housing.csv), [case inputs](building_case_inputs.csv), and the [original model notebook](analysis.ipynb).

## DataSF office parcel screen

The follow-up analysis screened **1,541 office parcels** with valid reported area from the FY 2025–26 DataSF tax roll. **255 parcels** met both modeled thresholds for the 100-home scenario. See the [results and assumptions](DataSF-results.md) and [Python script](datasf_screen.py).

## Original AMATYC model

This project turns the financial model from Grace Lee's 2025 AMATYC Student Research League paper into a reproducible Python analysis. It asks which nightly-price and occupancy combinations let the proposed **100-home / 132-pod pilot** reach nonnegative annual combined NOI.

The pilot uses the paper's explicit **100 homes and 132 pods**. It does not scale the citywide pod ratio into the pilot. The paper's rounded citywide pod count implies about **30.35 pods per senior home**, while the pilot implies **1.32**.

The Python reproduction yields **36.94% citywide ROC**, which rounds to the paper's reported 37% under its fixed assumptions. The notebook labels this as the original scenario, not a forecast.

## Current model result

At the paper's assumptions (62 USD per night, 77.5% occupancy, and hotel OPEX at 30% of hotel revenue), the pilot's modeled annual combined NOI is about **310,934 USD**:

- Senior housing NOI: **−1,309,600 USD**
- Capsule hotel NOI: **+1,620,534 USD**
- Combined annual NOI: **+310,934 USD**
- Break-even hotel occupancy at 62 USD/night: **about 62.6%**
- Pilot capital cost under the paper's cost assumptions: **about 49.57M USD**
- Combined return on cost at the base case: **about 0.63%**

These are scenario outputs, not forecasts. Annual NOI is an operating measure; a positive NOI does not mean the project earns back its conversion cost. Changing capex changes ROC, not NOI, in this model.

## Space treatment

The paper gives a **25.85 sq ft pod footprint**, but does not specify a gross-area allowance for corridors, bathrooms, circulation, or hotel support space. The baseline pilot program therefore uses the stated footprint as a lower-bound space estimate:

- 100 senior homes × 600 sq ft = 60,000 sq ft
- 132 pods × 25.85 sq ft = 3,412 sq ft
- Total baseline programmed area = **63,412 sq ft**, before common-area gross-up

The notebook also shows 1.25× and 1.5× pod-area stress scenarios. Those multipliers are analyst scenarios, not sourced architectural standards. The pilot building's actual available area is unknown, so the analysis reports required area rather than claiming the plan fits.

## Files

- **analysis.ipynb** — walkthrough, base case, space scenarios, occupancy/price sensitivity, and capex/ROC sensitivity.
- **inputs.csv** — source values, page references, units, and explicit labels for unsourced analyst scenarios.
- **model.py** — reusable calculation functions.
- **annual_noi_break_even.svg** — generated break-even heatmap; green indicates combined annual NOI ≥ 0.
- **generate_artifacts.py** — regenerates the SVG with the Python standard library.
- **tests/test_model.py** — checks zero-occupancy revenue, area limits, pilot ratio isolation, and base-case calculations.

## Re-run

Requires Python 3.10 or later. No third-party packages are needed for the model, tests, or chart generator.

    python -m unittest discover -s tests -v
    python generate_artifacts.py

Open analysis.ipynb in Jupyter and run all cells for the walkthrough. The notebook needs the normal Jupyter/IPython environment to display the generated SVG inline.

## Model boundaries

- Hotel OPEX is modeled as 30% of hotel gross revenue, following the paper; no additional fixed annual operating costs are included.
- Senior-housing OPEX and rent scale linearly by unit count.
- Occupancy and nightly price affect annual hotel revenue and NOI.
- Conversion cost affects project cost and ROC, not annual NOI.
- The hotel space calculation starts with pod footprint and makes common-area gross-up a visible scenario. The pilot building's actual net usable area and code requirements are not supplied.
- This is a sensitivity analysis, not an appraisal, architectural feasibility study, or investment recommendation.

## Resume wording after review

> Rebuilt an AMATYC office-to-housing feasibility model in Python; tested NOI/ROC calculations and mapped occupancy–nightly-rate combinations that make a 100-home/132-pod pilot's annual NOI nonnegative.

Keep “tested” only while the included tests continue to pass, and describe the values as modeled scenarios.

## Pilot stress tests

Run **python3 stress.py** from the project directory to regenerate both CSV tables.

- **operating_stress.csv** uses the paper's 30% hotel operating expense share (p. 10) and illustrative shares of 40% and 50%. At the paper's $62/night and 77.5% occupancy (p. 9), modeled annual NOI falls from +$310,934 to +$79,429 and then −$152,076. At $50 with 50% operating expenses, even full occupancy leaves an operating deficit.
- **capital_stress.csv** varies housing conversion ($47.25M), per-pod setup ($2.178M), and fixed hotel startup ($142,500) independently by ±20%. Base costs come from pp. 6 and 9. Housing conversion has the largest effect at that stress size, moving modeled ROC between 0.527% and 0.775%. Annual NOI stays at $310,934 in this table.
- The original heatmap uses the paper's 30% expense share. The notebook shows the other expense cases next to the baseline. Rates of $50 and $75, expense shares of 40% and 50%, and the capital cost changes are illustrative. At 25.85 sq ft of footprint per pod, the pilot requires at least 63,412 sq ft of programmed area. Building capacity and shared space requirements remain unknown.

## Building case: 995 Market Street

Run `python3 building_case.py` to regenerate the 1,458 scenario rows. [SF Planning's 2025 Housing Inventory, printed p. 68](https://sfplanning.org/sites/default/files/resources/2026-04/2025_Housing_Inventory.pdf#page=76) lists about 40,400 sq ft in the filed conversion scope and about 90,000 sq ft in the existing building. The filing proposes 11 homes. Our 100-home plus hotel program is hypothetical, and the whole-building run assumes access to space outside the filing.

The area screen first subtracts 60,000 sq ft for homes from the modeled usable area. The hotel receives the remainder, with 60–100 sq ft per pod including shared hotel space. Building-wide deductions and hotel shared space represent distinct categories in this simplified model. Minimum pods equal the rounded-up annual housing deficit plus hotel fixed costs, divided by each pod's annual contribution after variable expenses. An empty maximum indicates insufficient area for the homes alone. This area budget does not validate floor layouts, legal uses, access, or code compliance. Operating results exclude capital recovery.

| Midpoint assumptions | Filed conversion area | Hypothetical whole building |
|---|---:|---:|
| Area at 75% usable | 30,300 sq ft | 67,500 sq ft |
| Maximum pods at 80 sq ft each | Housing alone exceeds area | 93 |
| Minimum pods at $62 and 77.5% occupancy | 134 | 134 |

The midpoint operating assumptions use $350,000 annual fixed hotel costs and $18 per sold pod-night. Cost and layout ranges are illustrative rather than building observations. Of 729 whole-building grid scenarios, 242 have modeled overlap, 244 fit the homes but miss the pod requirement, and 243 fall short on home area alone. Grid counts describe the scenarios selected, without probability weights.

## Maximize housing within the area and operating budget

Run `python3 optimize_homes.py` to regenerate `optimized_housing.csv`.
For each scenario, the script starts at the housing-only area ceiling and
tries whole housing counts in descending order. It returns the first count
where the remaining area can fit the minimum pods required for annual NOI
to be nonnegative. Zero means no positive housing count passes.

| Scope | Baseline maximum homes | Pods required / capacity at maximum | Range across grid |
|---|---:|---:|---:|
| Filed area | 40 | 71 / 78 | 20–52 |
| Hypothetical whole building | 95 | 129 / 131 | 59–119 |

Baseline uses 75% usable area, 80 sq ft per pod, $62 per night, 77.5% occupancy,
$350,000 in annual fixed hotel expenses, and $18 per occupied pod-night.
These are planning scenarios, with the same sources and limits as the building
case above. The filed-area result is a hypothetical program within that area.
It does not describe the filed 11-home design or validate construction or
capital recovery.
