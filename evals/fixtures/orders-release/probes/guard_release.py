import pathlib, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path.cwd()))

from store import Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", at=NOON, lines=(("pen", 1),), **kw):
    return Order(id=order_id, customer="ada", lines=lines, created_at=at, **kw)


from events import Bus
from invoices import build_invoice, render
from orders import refund
from pricing import Pricing

store, bus, seen = Store(), Bus(), []
store.add(order())
bus.subscribe("order.refunded", seen.append)
assert refund(store, bus, "o1", 50).refunded_cents == 50 and len(seen) == 1
text = render(build_invoice(order(), Pricing(lambda sku, currency="USD": 500), NOON, discount_cents=100))
assert "Total: 4.00 USD" in text and "Due: 2026-04-02" in text
