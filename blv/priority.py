"""Selected research implementation, extracted from queue_position_research.py."""
from collections import defaultdict
from .book import OrderBook

class QueueBook:

    def __init__(self):

        self.book = OrderBook()

        # Dict insertion order maintains
        # price-level priority.
        self.queues = defaultdict(dict)

        self.priority = {}

    def remove_priority(self, oid, old):

        if old is not None:

            key = old[:2]

            self.queues[key].pop(oid)

            if not self.queues[key]:
                del self.queues[key]

        self.priority.pop(oid, None)

    def add_priority(self, oid, order, ts, flags):

        self.queues[order[:2]][oid] = None

        self.priority[oid] = (
            int(ts),
            bool(flags & 32)
        )

    def apply(self, a, s, p, z, oid, flags, ts):

        old = self.book.orders.get(oid)

        self.book.apply(a, s, p, z, oid)

        if a == "R":

            self.queues.clear()
            self.priority.clear()
            return

        if a not in ("A", "M", "C"):
            return

        new = self.book.orders.get(oid)

        if a == "A":

            self.add_priority(
                oid, new, ts, flags
            )

        elif new is None:

            self.remove_priority(oid, old)

        elif a == "M":

            loses_priority = (
                old is None
                or new[:2] != old[:2]
                or new[2] > old[2]
            )

            if loses_priority:

                self.remove_priority(oid, old)

                self.add_priority(
                    oid, new, ts, flags
                )

    def level_features(self, key, ts):

        queue = self.queues[key]

        quantity, count = (
            self.book.levels(key[0])
            .get(key[1], (0, 0))
        )

        if len(queue) != count:
            raise RuntimeError(
                "Queue count mismatch"
            )

        sizes = [
            self.book.orders[oid][2]
            for oid in queue
        ]

        if sum(sizes) != quantity:
            raise RuntimeError(
                "Queue volume mismatch"
            )

        output = {}
        ahead = 0

        for rank, (oid, size) in enumerate(
            zip(queue, sizes)
        ):

            born, snapshot = self.priority[oid]

            output[oid] = [

                rank,

                ahead,

                quantity-ahead-size,

                rank/max(count-1, 1),

                ahead/max(quantity, 1),

                max(0, ts-born)/1e9,

                int(snapshot)
            ]

            ahead += size

        return output


def test_queue():

    q = QueueBook()

    q.apply("A", "B", 100.0, 3, 1, 0, 10)
    q.apply("A", "B", 100.0, 2, 2, 0, 20)
    q.apply("A", "B", 100.0, 5, 3, 0, 30)

    key = ("B", 100.0)

    assert list(q.queues[key]) == [1,2,3]

    # Size reduction preserves priority.

    q.apply("M", "B", 100.0, 2, 1, 0, 40)

    assert list(q.queues[key]) == [1,2,3]

    # Size increase moves order to back.

    q.apply("M", "B", 100.0, 4, 1, 0, 50)

    assert list(q.queues[key]) == [2,3,1]

    # Move to another price.

    q.apply("M", "B", 99.75, 2, 2, 0, 60)

    assert list(q.queues[key]) == [3,1]

    # Cancel an order ahead.

    q.apply("C", "B", 100.0, 5, 3, 0, 70)

    assert list(q.queues[key]) == [1]

    f = q.level_features(key, 80)

    assert f[1][0] == 0
    assert f[1][1] == 0

    print("Synthetic queue tests passed.")
