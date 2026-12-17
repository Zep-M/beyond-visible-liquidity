"""Selected research implementation, extracted from event_wall_labels.py."""
import numpy as np
NS = 1_000_000_000
TICK = 0.25
CONTACT_NS = 10*NS
REACTION_NS = 5*NS
EPISODE_NS = 15*NS
REJECTION_TICKS = 4

def make_state(row):

    return {

        "date":str(row.date),
        "timestamp":int(row.timestamp),

        "side":row.side,
        "distance":int(row.distance),

        "price":float(row.price),

        "depth_t":int(row.depth_t),

        "wall_p95":int(row.wall_p95),
        "wall_10":int(row.wall_10),
        "wall_20":int(row.wall_20),
        "wall_40":int(row.wall_40),

        "old_first_outcome":
            row.first_outcome,

        "old_reaction":
            row.reaction,

        "event_first_outcome":(

            "INITIALLY_EMPTY"

            if row.depth_t == 0

            else "PENDING"
        ),

        "event_first_ns":-1,

        "event_contact_ns":-1,

        "contact_event_number":-1,

        "event_contact_kind":"",

        "event_depth_at_contact":np.nan,

        "contact_mid_ticks":np.nan,

        "contact_and_zero_same_event":0,

        "contact_and_through_same_event":0,

        "bypass_and_zero_same_event":0,

        "event_reaction":"NOT_APPLICABLE",

        "event_reaction_ns":-1
    }


def set_first(state,outcome,ts):

    state["event_first_outcome"] = outcome

    state["event_first_ns"] = int(ts)


def set_reaction(state,outcome,ts):

    state["event_reaction"] = outcome

    state["event_reaction_ns"] = int(ts)


def update_state(
    state,
    ts,
    event_number,
    own_quote,
    mid_ticks,
    depth,
    trade_at,
    trade_through
):

    start = state["timestamp"]

    side = state["side"]

    direction = (
        1 if side == "A" else -1
    )

    price = state["price"]

    first = state["event_first_outcome"]

    if first == "PENDING":

        if ts >= start+CONTACT_NS:

            set_first(
                state,
                "NEITHER",
                start+CONTACT_NS
            )

            return

        quote_contact = own_quote == price

        quote_bypass = (

            direction*(own_quote-price) > 0
        )

        contact = quote_contact or trade_at

        bypass = quote_bypass or trade_through

        zero = depth == 0

        # Contact takes precedence when
        # actual contact is observed.
        #
        # Simultaneous zero depth and/or
        # trade-through are explicitly flagged.
        # We do NOT infer their within-event
        # causal ordering.

        if contact:

            set_first(
                state,
                "CONTACT",
                ts
            )

            state["event_contact_ns"] = int(ts)

            state["contact_event_number"] = (
                int(event_number)
            )

            state["event_depth_at_contact"] = (
                int(depth)
            )

            state["contact_mid_ticks"] = (
                float(mid_ticks)
            )

            state["event_contact_kind"] = (

                "TRADE_AND_QUOTE"

                if trade_at and quote_contact

                else "TRADE_ONLY"

                if trade_at

                else "QUOTE_ONLY"
            )

            state["contact_and_zero_same_event"] = (
                int(zero)
            )

            state[
                "contact_and_through_same_event"
            ] = int(trade_through)

            state["event_reaction"] = (
                "PENDING"
            )

            if trade_through:

                set_reaction(

                    state,

                    "IMMEDIATE_THROUGH",

                    ts
                )

            return

        if bypass:

            set_first(

                state,

                "BYPASS",

                ts
            )

            state["bypass_and_zero_same_event"] = (
                int(zero)
            )

            return

        if zero:

            set_first(

                state,

                "DISAPPEARED",

                ts
            )

            return

    elif (

        first == "CONTACT"

        and state["event_reaction"] == "PENDING"

    ):

        contact_ns = state["event_contact_ns"]

        if ts >= contact_ns+REACTION_NS:

            set_reaction(

                state,

                "CONSOLIDATION",

                contact_ns+REACTION_NS
            )

            return

        rejection = (

            direction*(

                mid_ticks
                - state["contact_mid_ticks"]

            ) <= -REJECTION_TICKS
        )

        if trade_through and rejection:

            set_reaction(

                state,

                "SAME_EVENT_BOTH",

                ts
            )

        elif trade_through:

            set_reaction(
                state,
                "BREAKOUT",
                ts
            )

        elif rejection:

            set_reaction(
                state,
                "REJECTION",
                ts
            )


def censor(state,ts):

    if state["event_first_outcome"] == "PENDING":

        set_first(
            state,
            "CENSORED_BOOK",
            ts
        )

    elif state["event_reaction"] == "PENDING":

        set_reaction(
            state,
            "CENSORED_BOOK",
            ts
        )


def finalize(state):

    if state["event_first_outcome"] == "PENDING":

        set_first(

            state,

            "NEITHER",

            state["timestamp"]+CONTACT_NS
        )

    if state["event_reaction"] == "PENDING":

        set_reaction(

            state,

            "CONSOLIDATION",

            state["event_contact_ns"]+REACTION_NS
        )

    return state


def test_labels():

    from types import SimpleNamespace

    row = SimpleNamespace(

        date="TEST",
        timestamp=0,

        side="A",
        distance=2,
        price=100.50,

        depth_t=20,

        wall_p95=1,
        wall_10=1,
        wall_20=1,
        wall_40=0,

        first_outcome="TIE",

        reaction="NOT_APPLICABLE"
    )

    # Contact followed by actual breakout.

    s = make_state(row)

    update_state(

        s,NS,1,
        100.50,401.5,
        12,False,False
    )

    assert s["event_first_outcome"] == "CONTACT"

    update_state(

        s,2*NS,2,
        100.75,402.5,
        0,False,True
    )

    assert s["event_reaction"] == "BREAKOUT"

    # Disappearance without contact.

    s = make_state(row)

    update_state(

        s,NS,1,
        100.00,399.5,
        0,False,False
    )

    assert (

        s["event_first_outcome"]
        == "DISAPPEARED"
    )

    # Bypass and zero depth in same event.

    s = make_state(row)

    update_state(

        s,NS,1,
        100.75,402.0,
        0,False,False
    )

    assert s["event_first_outcome"] == "BYPASS"

    assert s["bypass_and_zero_same_event"] == 1

    # Wall swept within a single event.

    s = make_state(row)

    update_state(

        s,NS,1,
        100.75,402.0,
        0,True,True
    )

    assert s["event_first_outcome"] == "CONTACT"

    assert (

        s["event_reaction"]
        == "IMMEDIATE_THROUGH"
    )

    # Rejection before breakout.

    s = make_state(row)

    update_state(

        s,NS,1,
        100.50,401.5,
        12,False,False
    )

    update_state(

        s,2*NS,2,
        99.50,397.5,
        12,False,False
    )

    assert s["event_reaction"] == "REJECTION"

    # Contact horizon ends before event.

    s = make_state(row)

    update_state(

        s,11*NS,1,
        100.50,401.5,
        12,True,False
    )

    assert s["event_first_outcome"] == "NEITHER"

    # Buy-side symmetry.

    row.side = "B"

    s = make_state(row)

    update_state(

        s,NS,1,
        100.50,402.5,
        12,False,False
    )

    update_state(

        s,2*NS,2,
        101.50,406.5,
        12,False,False
    )

    assert s["event_reaction"] == "REJECTION"

    print("Synthetic event-label tests passed.")


def get_depth(queue,side,price):

    levels = (

        queue.book.bids

        if side == "B"

        else queue.book.asks
    )

    return int(
        levels.get(price,(0,0))[0]
    )


def trade_evidence(records):

    buy_prices = set()
    sell_prices = set()

    for a,s,p,z,oid,flags in records:

        if a != "T" or z <= 0:
            continue

        if s == "B":

            buy_prices.add(float(p))

        elif s == "A":

            sell_prices.add(float(p))

    return (

        buy_prices,

        sell_prices,

        max(buy_prices,default=-np.inf),

        min(sell_prices,default=np.inf)
    )


def episode_done(states):

    return all(

        s["event_first_outcome"] != "PENDING"

        and s["event_reaction"] != "PENDING"

        for s in states
    )
