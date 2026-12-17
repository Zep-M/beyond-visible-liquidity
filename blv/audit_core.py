"""Selected research implementation, extracted from queue_batch_research.py."""
from collections import Counter

def audit_event(queue, pending, stats, ts, start):

    trades = [
        r for r in pending
        if r[0] == "T"
    ]

    if not trades:
        return

    stats["trade_events"] += 1

    if len(trades) != 1:

        stats["multiple_trades"] += 1
        return

    _, aggressor, price, qty, _, _ = trades[0]

    if aggressor not in ("A", "B") or qty <= 0:

        stats["invalid_trade"] += 1
        return

    passive = (
        "A" if aggressor == "B" else "B"
    )

    key = (passive, price)

    bbo = queue.book.bbo()

    if bbo is None:

        stats["missing_book"] += 1
        return

    best = (
        bbo[1] if passive == "A" else bbo[0]
    )

    if price != best:

        stats["not_at_pre_event_touch"] += 1
        return

    actual = Counter()

    for a, s, p, z, oid, f in pending:

        if (
            a == "F"
            and s == passive
            and p == price
        ):

            actual[oid] += z

    if sum(actual.values()) != qty:

        stats["fill_volume_mismatch"] += 1
        return

    for oid, filled in actual.items():

        order = queue.book.orders.get(oid)

        if order is None or order[:2] != key:

            stats["unknown_passive_order"] += 1
            return

        if filled > order[2]:

            stats["fill_exceeds_displayed"] += 1
            return

    visible_queue = queue.queues.get(key)

    if not visible_queue:

        stats["missing_queue"] += 1
        return

    visible_size = sum(
        queue.book.orders[oid][2]
        for oid in visible_queue
    )

    if qty > visible_size:

        stats["trade_exceeds_displayed"] += 1
        return

    # Allocation predicted using information
    # available before the completed event.

    expected = Counter()
    remaining = qty

    for oid in visible_queue:

        size = queue.book.orders[oid][2]

        execution = min(size, remaining)

        if execution > 0:

            expected[oid] = execution
            remaining -= execution

        if remaining == 0:
            break

    if remaining != 0:
        raise RuntimeError(
            "Incomplete FIFO allocation"
        )

    exact = expected == actual

    matched = sum(
        min(z, actual.get(oid, 0))
        for oid, z in expected.items()
    )

    stats["eligible_events"] += 1
    stats["eligible_contracts"] += qty

    stats["matched_contracts"] += matched
    stats["exact_matches"] += int(exact)

    # FIFO order matters only when multiple
    # orders compete for insufficient volume.

    contested = (
        len(visible_queue) > 1
        and qty < visible_size
    )

    if contested:

        stats["contested_events"] += 1
        stats["contested_contracts"] += qty

        stats["contested_exact"] += int(exact)

        stats["contested_matched_contracts"] += (
            matched
        )

    else:

        stats["uncontested_events"] += 1
        stats["uncontested_exact"] += int(exact)

    # Examine possible opening-period effects.

    if ts < start + 300_000_000_000:

        stats["opening_events"] += 1
        stats["opening_exact"] += int(exact)

    else:

        stats["later_events"] += 1
        stats["later_exact"] += int(exact)

    if not exact:

        stats["allocation_mismatches"] += 1

        # Descriptive diagnostic only.
        # This does not establish the cause.

        if any(
            a in ("A", "C", "M")
            and (s, p) == key
            for a, s, p, z, oid, f in pending
        ):

            stats[
                "mismatch_with_same_level_update"
            ] += 1
