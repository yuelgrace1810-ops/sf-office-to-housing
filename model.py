"""Reproducible AMATYC office-to-housing and capsule-hotel model.

Uses only the Python standard library. Inputs are read from inputs.csv; source
pages and analyst-created scenarios are kept with each input row.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

ROOT = Path(__file__).resolve().parent
INPUTS_PATH = ROOT / "inputs.csv"


@dataclass(frozen=True)
class ModelInputs:
    city_senior_units: int
    usable_conversion_area_sqft: float
    senior_unit_area_sqft: float
    senior_monthly_rent_usd: float
    senior_opex_per_unit_year_usd: float
    senior_conversion_cost_per_unit_usd: float
    pod_footprint_sqft: float
    hotel_price_per_night_usd: float
    hotel_occupancy: float
    hotel_opex_share: float
    hotel_installation_cost_per_pod_usd: float
    hotel_ffe_cost_per_pod_usd: float
    hotel_inventory_cost_per_pod_usd: float
    hotel_it_fixed_cost_usd: float
    hotel_recruitment_fixed_cost_usd: float
    pilot_senior_units: int
    pilot_pods: int
    days_per_year: int

    @property
    def hotel_capex_per_pod_usd(self) -> float:
        return (
            self.hotel_installation_cost_per_pod_usd
            + self.hotel_ffe_cost_per_pod_usd
            + self.hotel_inventory_cost_per_pod_usd
        )


def load_inputs(path: Path = INPUTS_PATH) -> tuple[ModelInputs, Dict[str, dict]]:
    """Read values and source metadata from the single documented input CSV."""
    rows: Dict[str, dict] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows[row["key"]] = row

    def number(key: str) -> float:
        return float(rows[key]["value"])

    model = ModelInputs(
        city_senior_units=int(number("city_senior_units")),
        usable_conversion_area_sqft=number("usable_conversion_area_sqft"),
        senior_unit_area_sqft=number("senior_unit_area_sqft"),
        senior_monthly_rent_usd=number("senior_monthly_rent_usd"),
        senior_opex_per_unit_year_usd=number("senior_opex_per_unit_year_usd"),
        senior_conversion_cost_per_unit_usd=number("senior_conversion_cost_per_unit_usd"),
        pod_footprint_sqft=number("pod_footprint_sqft"),
        hotel_price_per_night_usd=number("hotel_price_per_night_usd"),
        hotel_occupancy=number("hotel_occupancy"),
        hotel_opex_share=number("hotel_opex_share"),
        hotel_installation_cost_per_pod_usd=number("hotel_installation_cost_per_pod_usd"),
        hotel_ffe_cost_per_pod_usd=number("hotel_ffe_cost_per_pod_usd"),
        hotel_inventory_cost_per_pod_usd=number("hotel_inventory_cost_per_pod_usd"),
        hotel_it_fixed_cost_usd=number("hotel_it_fixed_cost_usd"),
        hotel_recruitment_fixed_cost_usd=number("hotel_recruitment_fixed_cost_usd"),
        pilot_senior_units=int(number("pilot_senior_units")),
        pilot_pods=int(number("pilot_pods")),
        days_per_year=int(number("analysis_days_per_year")),
    )
    return model, rows


def validate_scenario(occupancy: float, nightly_rate_usd: float, pods: int) -> None:
    if not 0 <= occupancy <= 1:
        raise ValueError("occupancy must be between 0 and 1")
    if nightly_rate_usd < 0:
        raise ValueError("nightly_rate_usd must be nonnegative")
    if pods < 0:
        raise ValueError("pods must be nonnegative")


def senior_noi(inputs: ModelInputs, units: int) -> float:
    if units < 0:
        raise ValueError("units must be nonnegative")
    annual_rent = inputs.senior_monthly_rent_usd * 12 * units
    annual_opex = inputs.senior_opex_per_unit_year_usd * units
    return annual_rent - annual_opex


def hotel_revenue(inputs: ModelInputs, pods: int, nightly_rate_usd: float, occupancy: float) -> float:
    validate_scenario(occupancy, nightly_rate_usd, pods)
    return pods * nightly_rate_usd * occupancy * inputs.days_per_year


def hotel_noi(inputs: ModelInputs, pods: int, nightly_rate_usd: float, occupancy: float) -> float:
    gross_revenue = hotel_revenue(inputs, pods, nightly_rate_usd, occupancy)
    return gross_revenue * (1 - inputs.hotel_opex_share)


def combined_noi(
    inputs: ModelInputs,
    senior_units: int,
    pods: int,
    nightly_rate_usd: float,
    occupancy: float,
) -> float:
    return senior_noi(inputs, senior_units) + hotel_noi(inputs, pods, nightly_rate_usd, occupancy)


def project_capex(
    inputs: ModelInputs,
    senior_units: int,
    pods: int,
    cost_multiplier: float = 1.0,
) -> float:
    if senior_units < 0 or pods < 0 or cost_multiplier < 0:
        raise ValueError("unit counts and cost multiplier must be nonnegative")
    housing = senior_units * inputs.senior_conversion_cost_per_unit_usd
    hotel = (
        pods * inputs.hotel_capex_per_pod_usd
        + inputs.hotel_it_fixed_cost_usd
        + inputs.hotel_recruitment_fixed_cost_usd
    )
    return (housing + hotel) * cost_multiplier


def return_on_cost(noi: float, capex: float) -> float:
    if capex <= 0:
        raise ValueError("capex must be positive")
    return noi / capex


def required_pilot_area_sqft(
    inputs: ModelInputs,
    senior_units: int,
    pods: int,
    pod_gross_area_multiplier: float = 1.0,
) -> float:
    """Net programmed area; pod multiplier is an explicit scenario, not sourced."""
    if senior_units < 0 or pods < 0 or pod_gross_area_multiplier < 1:
        raise ValueError("counts must be nonnegative and pod gross-area multiplier at least 1")
    senior_area = senior_units * inputs.senior_unit_area_sqft
    hotel_area = pods * inputs.pod_footprint_sqft * pod_gross_area_multiplier
    return senior_area + hotel_area


def check_area_capacity(required_sqft: float, available_sqft: float) -> bool:
    if required_sqft < 0 or available_sqft < 0:
        raise ValueError("areas must be nonnegative")
    if required_sqft > available_sqft:
        raise ValueError(
            f"program requires {required_sqft:,.1f} sq ft but only {available_sqft:,.1f} sq ft is available"
        )
    return True


def break_even_occupancy(
    inputs: ModelInputs, senior_units: int, pods: int, nightly_rate_usd: float
) -> float:
    """Occupancy needed for combined annual NOI >= 0; may exceed 1.0."""
    validate_scenario(0, nightly_rate_usd, pods)
    if pods == 0 or nightly_rate_usd == 0:
        return float("inf") if senior_noi(inputs, senior_units) < 0 else 0.0
    housing_deficit = -senior_noi(inputs, senior_units)
    if housing_deficit <= 0:
        return 0.0
    net_revenue_per_occupancy = (
        pods * nightly_rate_usd * inputs.days_per_year * (1 - inputs.hotel_opex_share)
    )
    return housing_deficit / net_revenue_per_occupancy


def pilot_summary(inputs: ModelInputs) -> dict:
    """Evaluate the explicit 100-unit/132-pod pilot, never citywide ratio scaling."""
    units, pods = inputs.pilot_senior_units, inputs.pilot_pods
    noi = combined_noi(
        inputs, units, pods, inputs.hotel_price_per_night_usd, inputs.hotel_occupancy
    )
    capex = project_capex(inputs, units, pods)
    city_hotel_area = (
        inputs.usable_conversion_area_sqft - inputs.city_senior_units * inputs.senior_unit_area_sqft
    )
    return {
        "senior_units": units,
        "pods": pods,
        "pilot_pods_per_home": pods / units,
        "citywide_pods_per_home": int(city_hotel_area / inputs.pod_footprint_sqft) / inputs.city_senior_units,
        "senior_noi_usd": senior_noi(inputs, units),
        "hotel_noi_usd": hotel_noi(
            inputs, pods, inputs.hotel_price_per_night_usd, inputs.hotel_occupancy
        ),
        "combined_noi_usd": noi,
        "capex_usd": capex,
        "roc": return_on_cost(noi, capex),
        "break_even_occupancy_at_paper_rate": break_even_occupancy(
            inputs, units, pods, inputs.hotel_price_per_night_usd
        ),
        "required_area_net_footprint_sqft": required_pilot_area_sqft(inputs, units, pods),
    }


def citywide_summary(inputs: ModelInputs) -> dict:
    """Reproduce the paper's citywide allocation and original modeled ROC scenario."""
    senior_area = inputs.city_senior_units * inputs.senior_unit_area_sqft
    hotel_area = inputs.usable_conversion_area_sqft - senior_area
    if hotel_area < 0:
        raise ValueError("senior housing area exceeds total usable conversion area")
    # The paper reports approximately 179,535 pods, which is the whole-pod floor.
    pods = int(hotel_area / inputs.pod_footprint_sqft)
    noi = combined_noi(
        inputs,
        inputs.city_senior_units,
        pods,
        inputs.hotel_price_per_night_usd,
        inputs.hotel_occupancy,
    )
    capex = project_capex(inputs, inputs.city_senior_units, pods)
    return {
        "senior_units": inputs.city_senior_units,
        "pods": pods,
        "senior_area_sqft": senior_area,
        "hotel_area_sqft": hotel_area,
        "pods_per_home": pods / inputs.city_senior_units,
        "senior_noi_usd": senior_noi(inputs, inputs.city_senior_units),
        "hotel_noi_usd": hotel_noi(
            inputs, pods, inputs.hotel_price_per_night_usd, inputs.hotel_occupancy
        ),
        "combined_noi_usd": noi,
        "capex_usd": capex,
        "roc": return_on_cost(noi, capex),
        "is_forecast": False,
    }
