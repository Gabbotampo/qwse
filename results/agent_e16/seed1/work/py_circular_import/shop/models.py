from dataclasses import dataclass

    def gross(self) -> int:
        from shop.pricing import price_with_vat
        return price_with_vat(self.net_cents)

VAT = 22  # percent


@dataclass
class Product:
    name: str
    net_cents: int

    def gross(self) -> int:
        return price_with_vat(self.net_cents)
