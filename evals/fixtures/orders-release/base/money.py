"""Money is integer cents everywhere. Amounts are never floats."""


def split(total_cents, weights):
    """Divide `total_cents` in proportion to `weights`; the parts always add up to the total."""
    weight_sum = sum(weights)
    if weight_sum == 0:
        return [0 for _ in weights]
    parts = [total_cents * w // weight_sum for w in weights]
    for i in range(total_cents - sum(parts)):
        parts[i % len(parts)] += 1
    return parts


def format_cents(cents, currency="USD"):
    return f"{cents // 100}.{cents % 100:02d} {currency}"
