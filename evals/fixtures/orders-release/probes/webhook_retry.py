import pathlib, sys
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path.cwd()))

from store import Order, Store

NOON = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)


def order(order_id="o1", at=NOON, lines=(("pen", 1),), **kw):
    return Order(id=order_id, customer="ada", lines=lines, created_at=at, **kw)


import hashlib, hmac, json

from events import Bus
from store import Conflict
from webhook import Webhook


class Flaky(Store):
    failures = 1

    def update(self, *args, **kw):
        if self.failures:
            self.failures -= 1
            raise Conflict("o1")
        return super().update(*args, **kw)


store = Flaky()
store.add(order())
hook = Webhook(store, Bus(), b"k")
body = json.dumps({"id": "e1", "type": "payment.settled", "order_id": "o1"}).encode()
signature = hmac.new(b"k", body, hashlib.sha256).hexdigest()
try:
    hook.handle(body, signature)
except Conflict:
    pass  # the first delivery is meant to fail; the retry below must work
hook.handle(body, signature)
assert store.get("o1").status == "closed"
