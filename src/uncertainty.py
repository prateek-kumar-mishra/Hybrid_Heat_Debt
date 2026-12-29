import numpy as np


def monte_carlo_savings_inr(
    base_kwh_saved: float,
    tariff_inr_per_kwh: float,
    n_samples: int = 2000,
    rel_sigma: float = 0.18,
    seed: int = 42,
) -> dict:
    rng = np.random.default_rng(seed)
    factors = np.clip(rng.normal(1.0, rel_sigma, size=n_samples), 0.3, 1.8)
    savings = base_kwh_saved * factors * tariff_inr_per_kwh
    return {
        "samples": savings,
        "p10": float(np.percentile(savings, 10)),
        "p50": float(np.percentile(savings, 50)),
        "p90": float(np.percentile(savings, 90)),
        "mean": float(np.mean(savings)),
    }