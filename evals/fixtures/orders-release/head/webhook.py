"""Payment provider webhooks. The provider resends an event until it gets a 200."""

import hashlib
import hmac
import json

from orders import close, refund


class Webhook:
    def __init__(self, store, bus, secret):
        self._store = store
        self._bus = bus
        self._secret = secret
        self._seen = set()

    def _signed(self, body, signature):
        expected = hmac.new(self._secret, body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

    def handle(self, body, signature):
        """Process one delivery and return the HTTP status to answer with."""
        if not self._signed(body, signature):
            return 401
        event = json.loads(body)
        if event["id"] in self._seen:
            return 200
        self._seen.add(event["id"])
        try:
            if event["type"] == "payment.settled":
                close(self._store, self._bus, event["order_id"])
            elif event["type"] == "payment.refunded":
                refund(self._store, self._bus, event["order_id"], event["amount_cents"])
        except Exception:
            return 500
        return 200
