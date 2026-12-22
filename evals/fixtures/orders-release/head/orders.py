"""Order actions."""


def close(store, bus, order_id):
    order = store.get(order_id)
    updated = store.update(order_id, order.version, status="closed")
    bus.publish("order.closed", {"id": order_id})
    return updated


def refund(store, bus, order_id, amount_cents):
    """Record a refund against an order and tell the customer about it."""
    if amount_cents <= 0:
        raise ValueError("refund must be positive")
    order = store.get(order_id)
    bus.publish("order.refunded", {"id": order_id, "amount_cents": amount_cents})
    return store.update(
        order_id,
        order.version,
        refunded_cents=order.refunded_cents + amount_cents,
    )


def subtotal_cents(order, pricing, currency="USD"):
    return sum(pricing.unit_cents(sku, currency) * quantity for sku, quantity in order.lines)
