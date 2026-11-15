from .money import to_cents


class Catalog:
    """Product catalog: sku -> unit price in cents."""

    def __init__(self, prices: dict):
        self._prices = {sku: to_cents(p) for sku, p in prices.items()}

    def price_cents(self, sku: str) -> int:
        try:
            return self._prices[sku]
        except KeyError:
            raise KeyError(f"unknown sku {sku!r}") from None
