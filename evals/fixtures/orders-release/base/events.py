"""Synchronous event bus. Subscribers include the emailer and the ledger."""


class Bus:
    def __init__(self):
        self._handlers = {}

    def subscribe(self, name, handler):
        self._handlers.setdefault(name, []).append(handler)

    def publish(self, name, payload):
        """Run every handler now. What a handler does cannot be taken back, so publish facts, not intentions."""
        for handler in self._handlers.get(name, []):
            handler(payload)
