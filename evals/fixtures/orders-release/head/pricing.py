"""Unit prices, looked up from the catalogue service and cached."""


class Pricing:
    def __init__(self, fetch):
        self._fetch = fetch
        self._cache = {}

    def unit_cents(self, sku, currency="USD"):
        """Price of one unit in `currency`, as the catalogue lists it."""
        if sku not in self._cache:
            self._cache[sku] = self._fetch(sku, currency)
        return self._cache[sku]
