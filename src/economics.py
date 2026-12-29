import pandas as pd


def simple_payback_years(capex_inr: float, annual_savings_inr: float) -> float | None:
    if annual_savings_inr <= 0:
        return None
    return round(capex_inr / annual_savings_inr, 2)


def co2_avoided_tonnes(kwh_saved: float, grid_ef_kg_per_kwh: float = 0.72) -> float:
    return (kwh_saved * grid_ef_kg_per_kwh) / 1000.0


def build_intervention_roadmap(
    annual_debt_kwh: float,
    annual_rec_heat_kwh_th: float,
    tariff_inr_per_kwh: float,
    grid_ef: float = 0.72,
) -> pd.DataFrame:
    """4-tier campus roadmap ordered from zero-CapEx to deep retrofit."""
    # Thermal offset value assuming electric geyser replacement (~0.92 eff)
    thermal_equiv_kwh = annual_rec_heat_kwh_th / 0.92

    interventions = [
        {
            "Tier": "Tier 1: Behavioral",
            "Intervention": "24°C Setpoint & Occupancy Discipline",
            "CapEx (₹)": 0.0,
            "Annual kWh Saved": annual_debt_kwh * 0.45,
            "Tag": "[E]",
        },
        {
            "Tier": "Tier 2: Maintenance",
            "Intervention": "Condenser Coil Cleaning & Shading",
            "CapEx (₹)": 12000.0,
            "Annual kWh Saved": annual_debt_kwh * 0.25,
            "Tag": "[E]",
        },
        {
            "Tier": "Tier 3: Heat Recovery",
            "Intervention": "Desuperheater Hot-Water Pre-Heat",
            "CapEx (₹)": 45000.0,
            "Annual kWh Saved": thermal_equiv_kwh,
            "Tag": "[X]",
        },
        {
            "Tier": "Tier 4: Retrofit",
            "Intervention": "High-COP Inverter / VFD Upgrade",
            "CapEx (₹)": 140000.0,
            "Annual kWh Saved": annual_debt_kwh * 0.30,
            "Tag": "[X]",
        },
    ]

    rows = []
    for item in interventions:
        sav_inr = item["Annual kWh Saved"] * tariff_inr_per_kwh
        co2_t = co2_avoided_tonnes(item["Annual kWh Saved"], grid_ef)
        payback = simple_payback_years(item["CapEx (₹)"], sav_inr)
        rows.append(
            {
                "Tier": item["Tier"],
                "Intervention": item["Intervention"],
                "CapEx (₹)": round(item["CapEx (₹)"], 0),
                "Annual Savings (kWh)": round(item["Annual kWh Saved"], 1),
                "Annual Savings (₹)": round(sav_inr, 0),
                "CO₂ Avoided (t/yr)": round(co2_t, 3),
                "Payback (yrs)": 0.0 if item["CapEx (₹)"] == 0 else (payback if payback is not None else float("inf")),
                "Tag": item["Tag"],
            }
        )
    return pd.DataFrame(rows)