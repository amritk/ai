"""Unit prices, looked up from the catalogue service and cached."""


class Pricing:
    def __init__(self, fetch):
        self._fetch = fetch
        self._cache = {}

    def unit_cents(self, sku):
        if sku not in self._cache:
            self._cache[sku] = self._fetch(sku)
        return self._cache[sku]
