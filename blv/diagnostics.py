"""Selected research implementation, extracted from age_placebo_analysis.py."""
import numpy as np

def make_permutation(codes, ordered, rng):

    randomized = np.lexsort((

        rng.random(len(codes)),

        codes
    ))

    permutation = np.empty(
        len(codes),dtype=np.int64
    )

    permutation[ordered] = randomized

    assert np.array_equal(

        codes[permutation],codes
    )

    return permutation


def test_permutation():

    codes = np.array([

        0,0,0,1,1,2,3,3
    ])

    ordered = np.argsort(
        codes,kind="stable"
    )

    p = make_permutation(

        codes,ordered,

        np.random.default_rng(42)
    )

    assert np.array_equal(

        np.sort(p),

        np.arange(len(codes))
    )

    assert np.array_equal(
        codes[p],codes
    )

    # Singleton group remains unchanged.
    assert p[5] == 5

    print("Synthetic placebo tests passed.")
