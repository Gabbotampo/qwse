from dataclasses import dataclass


@dataclass
class Item:
    sku: str
    unit_price_cents: int
    qty: int
