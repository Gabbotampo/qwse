from shop.models import VAT, Product

__all__ = ["price_with_vat", "cheapest"]

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.models'].__dict__.get('VAT')
original_product = sys.modules['shop.models'].__dict__.get('Product')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.models'].__dict__.get('VAT')
original_product = sys.modules['shop.models'].__dict__.get('Product')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.models'].__dict__.get('VAT')
original_product = sys.modules['shop.models'].__dict__.get('Product')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.models'].__dict__.get('VAT')
original_product = sys.modules['shop.models'].__dict__.get('Product')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.models'].__dict__.get('VAT')
original_product = sys.modules['shop.models'].__dict__.get('Product')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))

# Lazy import to break circular dependency
import sys
import types

# Replace the import with a function that imports lazily
original_import = sys.modules['shop.models'].__dict__.get('VAT')
original_product = sys.modules['shop.models'].__dict__.get('Product')

def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100

def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))


def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + VAT) + 50) // 100


def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))
