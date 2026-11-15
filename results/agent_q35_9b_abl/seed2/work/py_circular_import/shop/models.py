from dataclasses import dataclass

from shop.pricing import price_with_vat

VAT = 22  # percent


@dataclass
class Product:
    name: str
    net_cents: int

    def gross(self) -> int:
        return price_with_vat(self.net_cents)
