from shop.models import VAT, Product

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
