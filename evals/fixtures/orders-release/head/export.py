"""CSV export of every order, read in pages so a large store is never held twice."""

import csv
import io


def export_csv(store, page_size=50):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id", "customer", "status", "refunded_cents"])
    after = None
    while True:
        rows = store.page(after=after, limit=page_size)
        if not rows:
            return out.getvalue()
        for order in rows:
            writer.writerow([order.id, order.customer, order.status, order.refunded_cents])
        after = rows[-1].created_at
