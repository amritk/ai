"""Figures for the monthly finance pack."""


def open_order_count(store):
    return len(store.list_orders(status="open"))


def customers_with_open_orders(store):
    return sorted({o.customer for o in store.list_orders(status="open")})
