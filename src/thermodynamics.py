def derated_cop(
    cop_rated: float,
    outdoor_c: float,
    ref_outdoor_c: float = 35.0,
    penalty_per_c: float = 0.015,
) -> float:
    """Ambient-derated COP estimate clamped to a physical floor."""
    delta = max(0.0, outdoor_c - ref_outdoor_c)
    return max(1.2, cop_rated * (1.0 - penalty_per_c * delta))


def cooling_heat_debt_kwh(
    cooling_kwh_th: float,
    cop_actual: float,
    cop_target: float,
    is_technical_room: bool = False,
) -> float:
    """Excess electrical energy vs target COP; technical rooms are protected (OK-T)."""
    if is_technical_room or cop_actual <= 0 or cop_target <= 0:
        return 0.0
    actual_elec = cooling_kwh_th / cop_actual
    target_elec = cooling_kwh_th / cop_target
    return max(0.0, actual_elec - target_elec)


def cooling_intelligence_score(
    cop_actual: float,
    cop_target: float,
    indoor_c: float,
    setpoint_c: float,
    occupancy: int,
    ac_on: int,
    is_technical_room: bool = False,
) -> float:
    """0-100 score combining COP ratio, setpoint discipline, and occupancy awareness."""
    if is_technical_room:
        band_penalty = max(0.0, abs(indoor_c - setpoint_c) - 2.0) * 6.0
        cop_ratio = min(1.0, max(0.0, cop_actual / max(cop_target, 0.1)))
        return round(max(0.0, min(100.0, 55.0 * cop_ratio + 45.0 - band_penalty)), 1)

    cop_ratio = min(1.0, max(0.0, cop_actual / max(cop_target, 0.1)))
    overcool_c = max(0.0, setpoint_c - indoor_c)
    setpoint_score = max(0.0, 100.0 - overcool_c * 12.0)

    idle_penalty = 25.0 if (ac_on == 1 and occupancy == 0) else 0.0
    score = 0.55 * (cop_ratio * 100.0) + 0.45 * setpoint_score - idle_penalty
    return round(max(0.0, min(100.0, score)), 1)