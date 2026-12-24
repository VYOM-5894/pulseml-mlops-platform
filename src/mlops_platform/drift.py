"""Population Stability Index (PSI) & Kolmogorov-Smirnov drift detection."""

from typing import Any

import numpy as np
from scipy.stats import ks_2samp


def compute_psi(reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
    """Compute Population Stability Index between reference and production arrays."""
    ref = np.asarray(reference, dtype=float)
    cur = np.asarray(current, dtype=float)
    quantiles = np.linspace(0.0, 1.0, bins + 1)
    edges = np.quantile(ref, quantiles)
    edges[0] = -np.inf
    edges[-1] = np.inf

    ref_counts, _ = np.histogram(ref, bins=edges)
    cur_counts, _ = np.histogram(cur, bins=edges)

    eps = 1e-4
    ref_pct = np.maximum(ref_counts / max(len(ref), 1), eps)
    cur_pct = np.maximum(cur_counts / max(len(cur), 1), eps)
    psi = float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))
    return round(psi, 4)


def run_drift_check(shift: float = 0.0, seed: int = 42) -> dict[str, Any]:
    """Compare reference baseline vs. simulated production batch with configurable shift."""
    rng = np.random.default_rng(seed)
    ref_scores = np.clip(rng.beta(2.0, 5.5, size=600), 0.01, 0.99)
    cur_scores = np.clip(rng.beta(2.0, 5.5, size=600) + shift, 0.01, 0.99)

    psi = compute_psi(ref_scores, cur_scores, bins=10)
    ks_stat, ks_p = ks_2samp(ref_scores, cur_scores)

    if psi < 0.10:
        status = "STABLE"
    elif psi < 0.25:
        status = "MODERATE_SHIFT"
    else:
        status = "DRIFT_ALERT"

    return {
        "psi": psi,
        "ks_statistic": round(float(ks_stat), 4),
        "ks_p_value": round(float(ks_p), 6),
        "shift_applied": shift,
        "status": status,
        "ref_mean": round(float(ref_scores.mean()), 4),
        "cur_mean": round(float(cur_scores.mean()), 4),
    }


def run_multi_feature_drift(shift: float = 0.0, seed: int = 42) -> dict[str, Any]:
    """Audit PSI & KS drift across 3 simulated FinShield monitoring features."""
    rng = np.random.default_rng(seed)
    features = {
        "credit_score_norm": (rng.normal(0.65, 0.12, 500), -shift * 0.8),
        "debt_to_income": (rng.beta(2.2, 5.5, 500), shift),
        "loan_to_income": (rng.beta(2.0, 6.0, 500), shift * 0.7),
    }
    rows: list[dict[str, Any]] = []
    for name, (ref, delta) in features.items():
        cur = rng.choice(ref, size=len(ref), replace=True) + delta + rng.normal(0, 0.01, len(ref))
        psi = compute_psi(ref, cur, bins=10)
        _, pval = ks_2samp(ref, cur)
        st = "STABLE" if psi < 0.10 else ("MODERATE_SHIFT" if psi < 0.25 else "DRIFT_ALERT")
        rows.append(
            {
                "feature": name,
                "psi": psi,
                "ks_p_value": round(float(pval), 5),
                "status": st,
            }
        )
    max_psi = max(r["psi"] for r in rows)
    overall = (
        "STABLE"
        if max_psi < 0.10
        else ("MODERATE_SHIFT" if max_psi < 0.25 else "DRIFT_ALERT")
    )
    return {"overall_status": overall, "max_psi": max_psi, "features": rows}
