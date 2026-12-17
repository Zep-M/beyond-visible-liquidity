"""Selected research implementation, extracted from orderbook.py."""
from sortedcontainers import SortedDict

class OrderBook:

    def __init__(self):
        self.orders = {}
        self.bids = SortedDict()
        self.asks = SortedDict()
        self.unknown_modifies = 0

    def clear(self):
        self.orders.clear()
        self.bids.clear()
        self.asks.clear()

    def levels(self, side):
        if side == "B":
            return self.bids
        if side == "A":
            return self.asks
        raise ValueError(f"Invalid side: {side}")

    def update_level(self, side, price, qty, count):

        levels = self.levels(side)
        old_qty, old_count = levels.get(price, (0, 0))

        new_qty = old_qty + qty
        new_count = old_count + count

        if new_qty < 0 or new_count < 0:
            raise ValueError("Negative book depth")

        if (new_qty == 0) != (new_count == 0):
            raise ValueError("Inconsistent level")

        if new_qty == 0:
            levels.pop(price, None)
        else:
            levels[price] = (new_qty, new_count)

    def add(self, oid, side, price, size):

        if oid in self.orders:
            raise ValueError(f"Duplicate order: {oid}")

        if size <= 0:
            raise ValueError("Invalid order size")

        self.orders[oid] = (side, price, size)
        self.update_level(side, price, size, 1)

    def cancel(self, oid, side, price, size):

        old_side, old_price, old_size = self.orders[oid]

        if side != old_side or price != old_price:
            raise ValueError(f"Cancel mismatch: {oid}")

        if size <= 0 or size > old_size:
            raise ValueError(f"Invalid cancel: {oid}")

        remaining = old_size - size

        if remaining == 0:
            del self.orders[oid]
            self.update_level(side, price, -size, -1)

        else:
            self.orders[oid] = (side, price, remaining)
            self.update_level(side, price, -size, 0)

    def modify(self, oid, side, price, size):

        old = self.orders.get(oid)

        if old is None:
            self.unknown_modifies += 1
            self.add(oid, side, price, size)
            return

        old_side, old_price, old_size = old

        if side != old_side:
            raise ValueError("Order changed side")

        self.update_level(
            old_side, old_price, -old_size, -1
        )

        del self.orders[oid]

        if size > 0:
            self.add(oid, side, price, size)

    def apply(self, action, side, price, size, oid):

        if action in ("T", "F", "N"):
            return

        if action == "R":
            self.clear()

        elif action == "A":
            self.add(oid, side, price, size)

        elif action == "C":
            self.cancel(oid, side, price, size)

        elif action == "M":
            self.modify(oid, side, price, size)

        else:
            raise ValueError(f"Unknown action: {action}")

    def bbo(self):

        if not self.bids or not self.asks:
            return None

        bid, (bid_size, bid_count) = self.bids.peekitem(-1)
        ask, (ask_size, ask_count) = self.asks.peekitem(0)

        return (
            bid, ask,
            bid_size, ask_size,
            bid_count, ask_count
        )

    def depth(self, n=10):

        bids = list(
            reversed(self.bids.items()[-n:])
        )

        asks = list(self.asks.items()[:n])

        return bids, asks
