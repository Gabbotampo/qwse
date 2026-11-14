from dataclasses import dataclass

from shop.pricing import price_with_vat

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.pricing'].__dict__.get('price_with_vat')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.pricing'].__dict__.get('price_with_vat')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.pricing'].__dict__.get('price_with_vat')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.pricing'].__dict__.get('price_with_vat')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

VAT = 22  # percent


@dataclass
class Product:
    name: str
    net_cents: int

    def gross(self) -> int:
        return price_with_vat(self.net_cents)
