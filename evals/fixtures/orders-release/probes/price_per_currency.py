import pathlib, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path.cwd()))

from store import Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", at=NOON, lines=(("pen", 1),), **kw):
    return Order(id=order_id, customer="ada", lines=lines, created_at=at, **kw)


from pricing import Pricing

pricing = Pricing(lambda sku, currency: {"USD": 100, "JPY": 15000}[currency])
assert pricing.unit_cents("pen", "USD") == 100
assert pricing.unit_cents("pen", "JPY") == 15000
