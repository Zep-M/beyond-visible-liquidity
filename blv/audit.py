"""Selected research implementation, extracted from queue_batch_v3.py."""
from . import refresh as rv
from . import audit_core as qb

def audited_class(stats, diagnostics,
                  instances, start, end):

    class AuditedRefreshQueue(
        rv.RefreshQueueBook
    ):

        def __init__(self):

            super().__init__()

            self.audit_pending = []

            instances.append(self)

        def apply(
            self, a, s, p, z,
            oid, flags, ts
        ):

            self.audit_pending.append(
                (a,s,p,z,oid,flags)
            )

            if not flags & 128:
                return

            pending = self.audit_pending

            context = None

            # Evaluate allocation before
            # applying any current-event updates.

            if start <= ts < end:

                previous = stats[
                    "contested_events"
                ]

                qb.audit_event(

                    self,

                    pending,

                    stats,

                    ts,

                    start
                )

                if (
                    stats["contested_events"]
                    > previous
                ):

                    context = rv.event_context(
                        self, pending
                    )

            # Apply the refresh-aware engine.
            # Only completed historical events
            # affect subsequent queue features.

            for record in pending:

                super().apply(
                    *record, ts
                )

            if context is not None:

                (
                    key,qty,orders,actual,
                    expected,cancellations
                ) = context

                exact = expected == actual

                removed_without_fill = {

                    oid

                    for oid,size in orders

                    if actual.get(oid,0) == 0

                    and cancellations[oid] >= size

                    and oid not in self.book.orders
                }

                # Retrospective classification.
                # Not used to modify pre-event
                # queue features or predictions.

                if not removed_without_fill:

                    diagnostics[
                        "no_cancel_events"
                    ] += 1

                    diagnostics[
                        "no_cancel_exact"
                    ] += int(exact)

                else:

                    diagnostics[
                        "same_event_cancel_events"
                    ] += 1

                    diagnostics[
                        "same_event_cancel_exact"
                    ] += int(exact)

                if not exact:

                    skipped = set(
                        expected-actual
                    )

                    filtered = [

                        (oid,size)

                        for oid,size in orders

                        if oid not in skipped
                    ]

                    alternative, remaining = (
                        rv.allocation(
                            filtered, qty
                        )
                    )

                    reconciled = (

                        skipped.issubset(
                            removed_without_fill
                        )

                        and remaining == 0

                        and alternative == actual
                    )

                    diagnostics[
                        "cancel_reconciled"
                    ] += int(reconciled)

                    diagnostics[
                        "unexplained"
                    ] += int(not reconciled)

            self.audit_pending.clear()

    return AuditedRefreshQueue
