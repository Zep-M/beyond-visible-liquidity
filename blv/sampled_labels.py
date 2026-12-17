"""Selected research implementation, extracted from deep_wall_research.py."""
import numpy as np
NS = 1_000_000_000
TICK = 0.25
GRID_NS = 50_000_000
CONTACT_STEPS = 200
REACTION_STEPS = 100
TOTAL_STEPS = 300
REJECTION_TICKS = 4

def first_true(mask):

    positions = np.flatnonzero(mask)

    return int(positions[0]) if len(positions) else -1


def step_ms(step):

    return step*50 if step >= 0 else np.nan


def time_ms(ts,start):

    return (ts-start)/1e6 if ts >= 0 else np.nan


def to_ticks(price):

    return int(round(float(price)/TICK))


def level_depth(queue,side,price):

    levels = (
        queue.book.bids
        if side == "B"
        else queue.book.asks
    )

    return int(levels.get(price,(0,0))[0])


def first_outcome(contact,zero,bypass):

    candidates = {

        "CONTACT":contact,

        "DISAPPEARED":zero,

        "QUOTE_BYPASS":bypass
    }

    available = {

        name:k

        for name,k in candidates.items()

        if k >= 0
    }

    if not available:
        return "NEITHER",-1

    earliest = min(available.values())

    winners = [

        name

        for name,k in available.items()

        if k == earliest
    ]

    if len(winners) != 1:
        return "TIE",earliest

    return winners[0],earliest


def reaction_outcome(penetration,rejection):

    if penetration < 0 and rejection < 0:
        return "CONSOLIDATION"

    if penetration == rejection:
        return "TIE"

    if penetration >= 0 and (
        rejection < 0
        or penetration < rejection
    ):
        return "QUOTE_PENETRATION"

    return "REJECTION"


def test_labels():

    assert first_true(
        [False,False,True]
    ) == 2

    assert first_true(
        [False,False]
    ) == -1

    assert first_outcome(
        10,20,-1
    ) == ("CONTACT",10)

    assert first_outcome(
        20,10,-1
    ) == ("DISAPPEARED",10)

    assert first_outcome(
        -1,10,10
    ) == ("TIE",10)

    assert first_outcome(
        -1,-1,12
    ) == ("QUOTE_BYPASS",12)

    assert reaction_outcome(
        5,10
    ) == "QUOTE_PENETRATION"

    assert reaction_outcome(
        10,5
    ) == "REJECTION"

    assert reaction_outcome(
        5,5
    ) == "TIE"

    assert reaction_outcome(
        -1,-1
    ) == "CONSOLIDATION"

    print("Synthetic wall label tests passed.")
