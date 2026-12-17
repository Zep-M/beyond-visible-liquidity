"""Artificial MBO records, not vendor market data."""
from dataclasses import dataclass
from .refresh import RefreshQueueBook

@dataclass(frozen=True)
class Message:
    action: str
    side: str
    price: float
    size: int
    order_id: int
    flags: int
    ts: int

    def apply_to(self, book: RefreshQueueBook) -> None:
        book.apply(self.action,self.side,self.price,self.size,self.order_id,self.flags,self.ts)


def example_stream():
    """Two bid orders, one ask; one full displayed fill and refresh."""
    return [Message("A","B",100,2,1,128,10), Message("A","B",100,3,2,128,20), Message("A","A",100.25,4,3,128,30), Message("T","A",100,2,99,0,40), Message("F","B",100,2,1,0,40), Message("M","B",100,2,1,128,40)]
