"""Selected research implementation, extracted from liquidity_decomposition.py."""
import numpy as np

def prepare(data):

    d = data.copy()

    d["D"] = d.depth_1s.astype(int)

    d["R"] = (
        d.retained_initial_1s.astype(int)
    )

    d["N"] = d.D - d.R

    assert (d.R >= 0).all()
    assert (d.N >= 0).all()

    assert (d.R <= d.depth_t).all()

    assert (d.R + d.N == d.D).all()

    initial = d.depth_t.to_numpy()

    d["retention_fraction"] = np.divide(

        d.R.to_numpy(dtype=float),

        initial,

        out=np.zeros(len(d)),

        where=initial > 0
    )

    assert (

        d.retention_fraction.between(0,1)

    ).all()

    return d
