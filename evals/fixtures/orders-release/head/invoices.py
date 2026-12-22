"""Invoices for closed orders."""

from dataclasses import dataclass
from datetime import datetime

from money import format_cents
from orders import subtotal_cents


@dataclass(frozen=True)
class Invoice:
    order_id: str
    currency: str
    lines: tuple  # of (sku, gross_cents, discount_cents)
    total_cents: int
    issued_at: datetime
    due_at: datetime


def due_date(issued_at):
    """Payment is due on the same day of the following month."""
    if issued_at.month == 12:
        return issued_at.replace(year=issued_at.year + 1, month=1)
    return issued_at.replace(month=issued_at.month + 1)


def build_invoice(order, pricing, issued_at, discount_cents=0, currency="USD"):
    """Price every line and spread an order-level discount across them."""
    subtotal = subtotal_cents(order, pricing, currency)
    if discount_cents > subtotal:
        raise ValueError("discount is larger than the order")
    lines = []
    for sku, quantity in order.lines:
        gross = pricing.unit_cents(sku, currency) * quantity
        share = round(discount_cents * gross / subtotal) if subtotal else 0
        lines.append((sku, gross, share))
    return Invoice(
        order_id=order.id,
        currency=currency,
        lines=tuple(lines),
        total_cents=subtotal - discount_cents,
        issued_at=issued_at,
        due_at=due_date(issued_at),
    )


def render(invoice):
    rows = [f"Invoice for order {invoice.order_id}"]
    for sku, gross, discount in invoice.lines:
        rows.append(f"{sku}: {format_cents(gross - discount, invoice.currency)}")
    rows.append(f"Total: {format_cents(invoice.total_cents, invoice.currency)}")
    rows.append(f"Due: {invoice.due_at:%Y-%m-%d}")
    return "\n".join(rows)
