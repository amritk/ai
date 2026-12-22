import pathlib, sys
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path.cwd()))

from store import Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", at=NOON, lines=(("pen", 1),), **kw):
    return Order(id=order_id, customer="ada", lines=lines, created_at=at, **kw)


from events import Bus
from orders import refund
from store import Conflict


class Racing(Store):
    def update(self, *args, **kw):
        raise Conflict("o1")


store, bus, seen = Racing(), Bus(), []
store.add(order())
bus.subscribe("order.refunded", seen.append)
try:
    refund(store, bus, "o1", 50)
except Conflict:
    pass  # raising is a correct answer too; publishing the event is not
assert seen == []
