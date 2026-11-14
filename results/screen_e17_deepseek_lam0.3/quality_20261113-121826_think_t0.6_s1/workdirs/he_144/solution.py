def simplify(x, n):
    x_parts = x.split('/')
    n_parts = n.split('/')
    x_num, x_den = int(x_parts[0]), int(x_parts[1])
    n_num, n_den = int(n_parts[0]), int(n_parts[1])
    product_num = x_num * n_num
    product_den = x_den * n_den
    return product_num % product_den == 0
