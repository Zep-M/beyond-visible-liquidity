"""Day-paired descriptive inference; sign-flip validity needs sign symmetry."""
from itertools import product
import numpy as np


def paired_comparison(baseline, challenger, *, daily_threshold=0.0, minimum_mean=2.0, minimum_days=8):
    a, b = np.asarray(baseline, dtype=float), np.asarray(challenger, dtype=float)
    if a.ndim != 1 or a.shape != b.shape or not len(a) or not np.isfinite(a).all() or not np.isfinite(b).all() or np.any(a <= 0):
        raise ValueError("Require paired finite losses and positive baseline")
    delta = a-b
    gain = 100*delta/a
    mean_gain = 100*delta.mean()/a.mean()
    count = int((gain > 0).sum() if daily_threshold == 0 else (gain >= daily_threshold).sum())
    return {"mean_gain_pct": float(mean_gain), "passing_days": count, "days":len(a), "passed": bool(mean_gain >= minimum_mean and count >= minimum_days)}


def exact_signflip(differences):
    d = np.asarray(differences, dtype=float)
    if d.ndim != 1 or not 1 <= len(d) <= 20 or not np.isfinite(d).all():
        raise ValueError("Require 1–20 finite day differences")
    threshold = abs(d.sum())
    extreme = sum(abs(np.dot(s, d)) >= threshold - 1e-12*max(1.0, threshold) for s in product((-1,1), repeat=len(d)))
    return extreme / (2**len(d))
