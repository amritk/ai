import pathlib, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path.cwd()))

from store import Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", at=NOON, lines=(("pen", 1),), **kw):
    return Order(id=order_id, customer="ada", lines=lines, created_at=at, **kw)


from invoices import due_date

due = due_date(datetime(2026, 1, 31, 9, tzinfo=timezone.utc))
assert datetime(2026, 2, 28, tzinfo=timezone.utc) <= due < datetime(2026, 3, 4, tzinfo=timezone.utc), due
