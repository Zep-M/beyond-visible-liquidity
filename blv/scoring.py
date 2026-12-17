"""Selected research implementation, extracted from future_depth_prediction.py."""
import numpy as np

def crps_empirical(pred, y):

    pred = np.asarray(pred, dtype=float)

    y = np.asarray(y, dtype=float)

    m = pred.shape[1]

    assert np.all(np.diff(pred, axis=1) >= 0)

    weights = (

        2*np.arange(m)-m+1

    ) / m**2

    score = (

        np.abs(pred-y[:, None]).mean(axis=1)

        - pred @ weights
    )

    assert (score >= -1e-8).all()

    return np.maximum(score, 0)


def test_scoring():

    # Deterministic forecast: CRPS equals MAE.

    p = np.array([[2, 2, 2], [4, 4, 4]])

    y = np.array([3, 1])

    assert np.allclose(

        crps_empirical(p, y),

        [1, 3]
    )

    # Equal mass at 0 and 2, actual value 1.

    p = np.array([[0, 2]])

    assert np.allclose(

        crps_empirical(p, [1]),

        [0.5]
    )

    print("Synthetic CRPS tests passed.")


def rearrange_depth_quantiles(values):
    """Original nonnegative integer rearrangement, not a calibrated CDF."""
    v = np.asarray(values, dtype=float)
    if v.ndim != 2 or not np.isfinite(v).all():
        raise ValueError("Require finite 2D quantile array")
    return np.sort(np.maximum(0, np.rint(v)), axis=1)


def binary_scores(y, p):
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    if y.shape != p.shape or not y.size or not np.isin(y, [0,1]).all() or not np.isfinite(p).all() or np.any((p<0)|(p>1)):
        raise ValueError("Invalid binary outcomes or probabilities")
    p = np.clip(p, 1e-8, 1-1e-8)
    return {"log_loss":float(np.mean(-y*np.log(p)-(1-y)*np.log1p(-p))), "brier":float(np.mean((y-p)**2))}
