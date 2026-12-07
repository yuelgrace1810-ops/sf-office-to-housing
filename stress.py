"""Generate pilot operating and capital sensitivity tables."""
import csv
from pathlib import Path

from model import load_inputs, hotel_revenue, pilot_summary, return_on_cost

ROOT = Path(__file__).resolve().parent


def analyze():
    inputs, sources = load_inputs()
    pilot = pilot_summary(inputs)
    homes, pods = pilot["senior_units"], pilot["pods"]
    housing_deficit = -pilot["senior_noi_usd"]
    operating = []
    for key in ("hotel_opex_share", "hotel_opex_stress_mid", "hotel_opex_stress_high"):
        source = sources[key]
        share = float(source["value"])
        for price in (50, inputs.hotel_price_per_night_usd, 75):
            full_revenue = hotel_revenue(inputs, pods, price, 1)
            threshold = housing_deficit / (full_revenue * (1 - share))
            operating.append(dict(
                hotel_opex_share=share, nightly_rate_usd=price,
                break_even_occupancy=round(threshold, 6),
                achievable_at_full_occupancy=threshold <= 1,
                noi_at_paper_occupancy_usd=round(
                    full_revenue * inputs.hotel_occupancy * (1 - share) - housing_deficit, 2
                ),
                opex_basis=source["classification"],
                rate_basis="paper p. 9" if price == inputs.hotel_price_per_night_usd else "illustrative",
            ))
    components = {
        "housing_conversion": homes * inputs.senior_conversion_cost_per_unit_usd,
        "per_pod_setup": pods * inputs.hotel_capex_per_pod_usd,
        "fixed_hotel_startup": inputs.hotel_it_fixed_cost_usd + inputs.hotel_recruitment_fixed_cost_usd,
    }
    capital = []
    for component, amount in components.items():
        for key in ("conversion_cost_multiplier_low", "conversion_cost_multiplier_base",
                    "conversion_cost_multiplier_high"):
            multiplier = float(sources[key]["value"])
            capex = pilot["capex_usd"] + amount * (multiplier - 1)
            capital.append(dict(
                component=component, multiplier=multiplier, component_baseline_usd=amount,
                total_capex_usd=round(capex, 2), combined_noi_usd=round(pilot["combined_noi_usd"], 2),
                roc=round(return_on_cost(pilot["combined_noi_usd"], capex), 8),
            ))
    return operating, capital


def write_tables():
    for filename, rows in zip(("operating_stress.csv", "capital_stress.csv"), analyze()):
        with (ROOT / filename).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    write_tables()
