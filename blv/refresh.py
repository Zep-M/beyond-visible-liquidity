"""Selected research implementation, extracted from queue_refresh_v3.py."""
from collections import Counter
from .priority import QueueBook

class RefreshQueueBook(QueueBook):

    def __init__(self):

        super().__init__()

        self.event_pending = []

        self.refresh_stats = Counter()

    def apply(
        self, a, s, p, z, oid, flags, ts
    ):

        self.event_pending.append(
            (a,s,p,z,oid,flags)
        )

        if not flags & 128:
            return

        records = self.event_pending

        fills = Counter()
        modified = Counter()
        added = set()

        aggressors = {
            o for a,s,p,z,o,f in records
            if a == "T"
        }

        reset = any(
            a == "R"
            for a,s,p,z,o,f in records
        )

        # Identify fills against orders
        # present before this complete event.

        for a,s,p,z,o,f in records:

            if a == "F":

                old = self.book.orders.get(o)

                if (
                    old is not None
                    and old[:2] == (s,p)
                    and o not in aggressors
                ):

                    fills[o] += z

            elif a == "M":

                modified[o] += 1

            elif a == "A":

                added.add(o)

        refresh_candidates = {}

        if not reset:

            for a,s,p,z,o,f in records:

                if a != "M":
                    continue

                old = self.book.orders.get(o)

                if (

                    old is not None

                    and old[:2] == (s,p)

                    and z > 0

                    and fills[o] >= old[2]

                    and modified[o] == 1

                    and o not in added

                ):

                    refresh_candidates[o] = old

        # Apply original book updates.
        # F records must not independently
        # decrement displayed book quantity.

        for a,s,p,z,o,f in records:

            super().apply(
                a,s,p,z,o,f,ts
            )

            if (
                a == "M"
                and o in refresh_candidates
            ):

                new = self.book.orders.get(o)

                if (
                    new is not None
                    and new[:2]
                    == refresh_candidates[o][:2]
                ):

                    key = new[:2]

                    level = self.queues[key]

                    self.refresh_stats[
                        "observed_refreshes"
                    ] += 1

                    if (
                        new[2]
                        == refresh_candidates[o][2]
                    ):

                        self.refresh_stats[
                            "same_size_refreshes"
                        ] += 1

                    if next(reversed(level)) != o:

                        self.refresh_stats[
                            "additional_queue_reorders"
                        ] += 1

                    # Refresh visible time priority,
                    # even when size remains unchanged.

                    level.pop(o)
                    level[o] = None

                    self.priority[o] = (
                        int(ts), False
                    )

        self.event_pending.clear()


def test_refresh():

    q = RefreshQueueBook()

    q.apply(
        "A","B",100.0,1,1,128,10
    )

    q.apply(
        "A","B",100.0,1,2,128,20
    )

    key = ("B",100.0)

    assert list(q.queues[key]) == [1,2]

    # Same displayed quantity without a fill:
    # preserve the original priority.

    q.apply(
        "M","B",100.0,1,1,128,30
    )

    assert list(q.queues[key]) == [1,2]

    # Full displayed fill followed by refresh.

    q.apply(
        "T","A",100.0,1,99,0,40
    )

    q.apply(
        "F","B",100.0,1,1,0,40
    )

    q.apply(
        "M","B",100.0,1,1,128,40
    )

    assert list(q.queues[key]) == [2,1]

    assert q.book.orders[1][2] == 1

    assert q.priority[1] == (40,False)

    # Ordinary partial execution:
    # retain priority.

    q2 = RefreshQueueBook()

    q2.apply(
        "A","B",100.0,3,1,128,10
    )

    q2.apply(
        "A","B",100.0,1,2,128,20
    )

    q2.apply(
        "T","A",100.0,1,99,0,30
    )

    q2.apply(
        "F","B",100.0,1,1,0,30
    )

    q2.apply(
        "M","B",100.0,2,1,128,30
    )

    assert list(q2.queues[key]) == [1,2]

    assert q2.book.orders[1][2] == 2

    assert q2.priority[1] == (10,False)

    print("Refresh priority tests passed.")


def allocation(orders, qty):

    result = Counter()

    for oid, size in orders:

        executed = min(size,qty)

        if executed > 0:
            result[oid] += executed

        qty -= executed

        if qty == 0:
            break

    return result, qty


def event_context(queue, pending):

    trades = [
        r for r in pending
        if r[0] == "T"
    ]

    _, aggressor, price, qty, _, _ = trades[0]

    passive = (
        "A" if aggressor == "B" else "B"
    )

    key = (passive,price)

    orders = [

        (oid,queue.book.orders[oid][2])

        for oid in queue.queues[key]
    ]

    actual = Counter()

    cancellations = Counter()

    for a,s,p,z,o,f in pending:

        if (s,p) != key:
            continue

        if a == "F":

            actual[o] += z

        elif a == "C":

            cancellations[o] += z

    expected, remaining = allocation(
        orders,qty
    )

    assert remaining == 0

    return (
        key,qty,orders,actual,
        expected,cancellations
    )
