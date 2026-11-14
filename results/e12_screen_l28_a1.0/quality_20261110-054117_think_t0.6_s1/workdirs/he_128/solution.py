def prod_signs(arr):
    if not arr:
        return None
    sum_magnitude = sum(abs(x) for x in arr)
    sign_product = 1
    for num in arr:
        if num == 0:
            sign_product = 0
            break
        elif num > 0:
            sign = 1
        else:
            sign = -1
        sign_product *= sign
    return sum_magnitude * sign_product
