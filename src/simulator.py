from pathlib import Path
import pandas as pd
from src.desuperheater import recoverable_heat_kwh
from src.economics import build_intervention_roadmap, co2_avoided_tonnes
from src.thermodynamics import (
    cooling_heat_debt_kwh,
    cooling_intelligence_score,
    derated_cop,
)
from src.uncertainty import monte_carlo_savings_inr


def run_audit_simulation(
    data_dir: str | Path = "data",
    tariff_inr_per_kwh: float | None = None,
    cop_target: float = 4.5,
    operating_hours_per_day: float = 8.0,
    operating_days_per_year: int = 240,
    outdoor_override_c: float | None = None,
    superheat_fraction: float = 0.12,
    hx_effectiveness: float = 0.65,
    grid_ef: float = 0.72,
    n_samples: int = 2000,
    uploaded_logs: pd.DataFrame | None = None,
) -> dict:
    data_path = Path(data_dir)
    site_df = pd.read_csv(data_path / "site_config.csv")
    site = dict(zip(site_df["key"], site_df["value"]))

    zones = pd.read_csv(data_path / "zones.csv").rename(columns={"tag": "zone_tag"})
    inv = pd.read_csv(data_path / "ac_inventory.csv").rename(columns={"tag": "inv_tag"})
    logs_raw = uploaded_logs.copy() if uploaded_logs is not None else pd.read_csv(data_path / "audit_logs.csv")
    logs = logs_raw.rename(columns={"tag": "log_tag"})

    tariff = float(tariff_inr_per_kwh if tariff_inr_per_kwh is not None else site.get("tariff_inr_per_kwh", 8.5))

    merged = logs.merge(zones, on="zone_id", how="left").merge(inv, on="zone_id", how="left")

    debt_list, rec_heat_list, cop_eff_list, cis_list, status_list = [], [], [], [], []

    for _, row in merged.iterrows():
        is_tech = str(row.get("room_type", "")).lower() == "technical"
        outdoor_c = float(outdoor_override_c if outdoor_override_c is not None else row["outdoor_c"])
        cop_eff = derated_cop(float(row["cop_rated"]), outdoor_c)
        ac_on = int(row["ac_on"])
        occ = int(row["occupancy"])

        # Scale hourly nameplate load by daily operating hours
        load_th_daily = float(row["cap_kw_th"]) * ac_on * operating_hours_per_day

        debt = cooling_heat_debt_kwh(
            cooling_kwh_th=load_th_daily,
            cop_actual=cop_eff,
            cop_target=cop_target,
            is_technical_room=is_tech,
        )
        reject_th = load_th_daily * (1.0 + 1.0 / max(cop_eff, 1.5))
        rec_heat = 0.0 if is_tech else recoverable_heat_kwh(reject_th, superheat_fraction, hx_effectiveness)

        cis = cooling_intelligence_score(
            cop_actual=cop_eff,
            cop_target=cop_target,
            indoor_c=float(row["indoor_c"]),
            setpoint_c=float(row["setpoint_c"]),
            occupancy=occ,
            ac_on=ac_on,
            is_technical_room=is_tech,
        )

        debt_list.append(round(debt, 2))
        rec_heat_list.append(round(rec_heat, 2))
        cop_eff_list.append(round(cop_eff, 2))
        cis_list.append(cis)
        status_list.append("OK-T Protected" if is_tech else ("High Debt" if debt > 5.0 else "Nominal"))

    merged["outdoor_eff_c"] = outdoor_override_c if outdoor_override_c is not None else merged["outdoor_c"]
    merged["cop_eff"] = cop_eff_list
    merged["heat_debt_kwh_day"] = debt_list
    merged["recoverable_heat_kwh_th_day"] = rec_heat_list
    merged["cis_score"] = cis_list
    merged["audit_status"] = status_list

    daily_debt = float(sum(debt_list))
    daily_rec_heat = float(sum(rec_heat_list))
    annual_debt_kwh = daily_debt * operating_days_per_year
    annual_rec_heat_kwh = daily_rec_heat * operating_days_per_year
    avg_cis = float(merged["cis_score"].mean()) if len(merged) else 0.0

    mc = monte_carlo_savings_inr(
        base_kwh_saved=annual_debt_kwh,
        tariff_inr_per_kwh=tariff,
        n_samples=n_samples,
    )
    roadmap = build_intervention_roadmap(annual_debt_kwh, annual_rec_heat_kwh, tariff, grid_ef)

    return {
        "rows": merged,
        "tariff": tariff,
        "daily_heat_debt_kwh": daily_debt,
        "annual_heat_debt_kwh": annual_debt_kwh,
        "daily_recoverable_heat_kwh_th": daily_rec_heat,
        "annual_co2_tonnes": co2_avoided_tonnes(annual_debt_kwh, grid_ef),
        "cooling_intelligence_score": avg_cis,
        "annual_savings_mc_inr": mc,
        "roadmap": roadmap,
    }