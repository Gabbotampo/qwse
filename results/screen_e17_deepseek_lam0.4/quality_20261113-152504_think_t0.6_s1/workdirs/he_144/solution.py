def simplify(x, n):
    x_parts = x.split('/')
    num_x = int(x_parts[0])
    den_x = int(x_parts[1])
    
    n_parts = n.split('/')
    num_n = int(n_parts[0])
    den_n = int(n_parts[1])
    
    num_product = num_x * num_n
    den_product = den_x * den_n
    
    return num_product % den_product == 0
