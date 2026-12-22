import pathlib, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path.cwd()))

from store import Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", at=NOON, lines=(("pen", 1),), **kw):
    return Order(id=order_id, customer="ada", lines=lines, created_at=at, **kw)


from invoices import build_invoice
from pricing import Pricing

order3 = order(lines=(("a", 1), ("b", 1), ("c", 1)))
invoice = build_invoice(order3, Pricing(lambda sku, currency="USD": 500), NOON, discount_cents=100)
assert sum(line[2] for line in invoice.lines) == 100, invoice.lines
