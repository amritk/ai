"""Order actions."""


def close(store, bus, order_id):
    order = store.get(order_id)
    updated = store.update(order_id, order.version, status="closed")
    bus.publish("order.closed", {"id": order_id})
    return updated


def subtotal_cents(order, pricing):
    return sum(pricing.unit_cents(sku) * quantity for sku, quantity in order.lines)
