import importlib

def price_with_vat(net_cents: int) -> int:
    import importlib
    models = importlib.import_module('shop.models')
    vat = models.VAT
    return (net_cents * (100 + vat) + 50) // 100


def price_with_vat(net_cents: int) -> int:
    return (net_cents * (100 + vat) + 50) // 100


def cheapest(products: list) -> Product:
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))
