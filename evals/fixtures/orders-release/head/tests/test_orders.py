import pathlib
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from events import Bus
from money import format_cents, split
from orders import close, subtotal_cents
from pricing import Pricing
from store import Conflict, Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", **kw):
    return Order(id=order_id, customer="ada", lines=(("pen", 2), ("ink", 1)), created_at=NOON, **kw)


class OrdersTest(unittest.TestCase):
    def test_close_updates_status_and_publishes(self):
        store, bus, seen = Store(), Bus(), []
        store.add(order())
        bus.subscribe("order.closed", seen.append)
        self.assertEqual(close(store, bus, "o1").status, "closed")
        self.assertEqual(seen, [{"id": "o1"}])

    def test_update_rejects_a_stale_version(self):
        store = Store()
        store.add(order())
        store.update("o1", 1, status="closed")
        with self.assertRaises(Conflict):
            store.update("o1", 1, status="open")

    def test_subtotal(self):
        prices = {"pen": 150, "ink": 700}
        self.assertEqual(subtotal_cents(order(), Pricing(lambda sku, currency: prices[sku])), 1000)

    def test_split_adds_up(self):
        self.assertEqual(split(100, [1, 1, 1]), [34, 33, 33])

    def test_format(self):
        self.assertEqual(format_cents(1005), "10.05 USD")


if __name__ == "__main__":
    unittest.main()
