"""Run: python -m examples.research_demo (after package installation)."""
from collections import Counter
import numpy as np
from blv.audit import audited_class
from blv.synthetic import example_stream
from blv.scoring import crps_empirical
from blv.inference import paired_comparison, exact_signflip


def main():
    stats, diagnostics = Counter(), Counter()
    book = audited_class(stats, diagnostics, [], 0, 1000)()
    for message in example_stream():
        message.apply_to(book)
    print("Synthetic BBO:", book.book.bbo())
    print("Queue after refresh:", list(book.queues[("B",100)]))
    print("FIFO audit:", dict(stats))
    print("CRPS for [0,2] at y=1:", crps_empirical([[0,2]],[1]))
    print("Synthetic comparison:", paired_comparison(np.ones(10), np.full(10,.97)))
    print("Synthetic sign-flip p:", exact_signflip(np.ones(10)))

if __name__ == "__main__":
    main()
