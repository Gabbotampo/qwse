from dataclasses import dataclass

VAT = 22  # percent

from shop.pricing import price_with_vat


@dataclass
class Product:
    name: str
    net_cents: int

    def gross(self) -> int:
        from shop.pricing import price_with_vat
        return price_with_vat(self.net_cents)
