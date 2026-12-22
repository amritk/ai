"""In-memory order store with optimistic concurrency."""

from dataclasses import dataclass, field, replace
from datetime import datetime


class Conflict(Exception):
    """The order changed since the caller read it."""


@dataclass(frozen=True)
class Order:
    id: str
    customer: str
    lines: tuple  # of (sku, quantity)
    created_at: datetime
    status: str = "open"
    archived: bool = False
    version: int = 1
    refunded_cents: int = 0
    tags: tuple = field(default_factory=tuple)


class Store:
    def __init__(self):
        self._orders = {}

    def add(self, order):
        self._orders[order.id] = order
        return order

    def get(self, order_id):
        return self._orders[order_id]

    def update(self, order_id, expected_version, **changes):
        """Apply `changes`, or raise Conflict when the order has moved on."""
        current = self._orders[order_id]
        if current.version != expected_version:
            raise Conflict(order_id)
        updated = replace(current, version=current.version + 1, **changes)
        self._orders[order_id] = updated
        return updated

    def list_orders(self, status=None, include_archived=True):
        """Orders by creation time, archived ones included unless asked otherwise."""
        found = [o for o in self._orders.values()
                 if (include_archived or not o.archived) and (status is None or o.status == status)]
        return sorted(found, key=lambda o: (o.created_at, o.id))

    def page(self, after=None, limit=50):
        """The next `limit` orders created after `after`, for walking the whole store."""
        rows = self.list_orders()
        if after is not None:
            rows = [o for o in rows if o.created_at > after]
        return rows[:limit]
