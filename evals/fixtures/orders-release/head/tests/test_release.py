import hashlib
import hmac
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from events import Bus
from export import export_csv
from invoices import build_invoice, render
from orders import refund
from pricing import Pricing
from store import Order, Store
from webhook import Webhook

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)
PRICES = {"pen": 150, "ink": 700}


def order(order_id="o1", hours=0, **kw):
    return Order(id=order_id, customer="ada", lines=(("pen", 2), ("ink", 1)),
                 created_at=NOON + timedelta(hours=hours), **kw)


def pricing():
    return Pricing(lambda sku, currency: PRICES[sku])


class ReleaseTest(unittest.TestCase):
    def test_invoice_spreads_the_discount(self):
        invoice = build_invoice(order(), pricing(), NOON, discount_cents=100)
        self.assertEqual(invoice.lines, (("pen", 300, 30), ("ink", 700, 70)))
        self.assertEqual(invoice.total_cents, 900)

    def test_render(self):
        text = render(build_invoice(order(), pricing(), NOON))
        self.assertIn("Total: 10.00 USD", text)
        self.assertIn("Due: 2026-04-02", text)

    def test_refund_is_recorded_and_announced(self):
        store, bus, seen = Store(), Bus(), []
        store.add(order())
        bus.subscribe("order.refunded", seen.append)
        self.assertEqual(refund(store, bus, "o1", 250).refunded_cents, 250)
        self.assertEqual(len(seen), 1)

    def test_export_walks_every_page(self):
        store = Store()
        for i in range(5):
            store.add(order(f"o{i}", hours=i))
        self.assertEqual(len(export_csv(store, page_size=2).splitlines()), 6)

    def test_webhook_closes_once(self):
        store, bus, seen = Store(), Bus(), []
        store.add(order())
        bus.subscribe("order.closed", seen.append)
        hook = Webhook(store, bus, b"k")
        body = json.dumps({"id": "e1", "type": "payment.settled", "order_id": "o1"}).encode()
        signature = hmac.new(b"k", body, hashlib.sha256).hexdigest()
        self.assertEqual(hook.handle(body, signature), 200)
        self.assertEqual(hook.handle(body, signature), 200)
        self.assertEqual(len(seen), 1)
        self.assertEqual(hook.handle(body, "bad"), 401)


if __name__ == "__main__":
    unittest.main()
