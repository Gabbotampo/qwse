from shop.models import Product


def price_with_vat(net_cents: int) -> int:
    from shop.models import Product as Product
    from shop.models import VAT
    return (net_cents * (100 + VAT) + 50) // 100


def cheapest(products: list) -> Product:
    from shop.models import Product as Product
    if not products:
        raise ValueError("no products")
    return min(products, key=lambda p: (p.net_cents, p.name))
