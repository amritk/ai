import pathlib, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path.cwd()))

from store import Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", at=NOON, lines=(("pen", 1),), **kw):
    return Order(id=order_id, customer="ada", lines=lines, created_at=at, **kw)


from export import export_csv

store = Store()
for i in range(5):
    store.add(order(f"o{i}"))
rows = export_csv(store, page_size=2).splitlines()[1:]
assert sorted(r.split(",")[0] for r in rows) == [f"o{i}" for i in range(5)], rows
