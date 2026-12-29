def recoverable_heat_kwh(
    reject_heat_kwh_th: float,
    superheat_fraction: float = 0.12,
    hx_effectiveness: float = 0.65,
) -> float:
    return max(0.0, reject_heat_kwh_th * superheat_fraction * hx_effectiveness)