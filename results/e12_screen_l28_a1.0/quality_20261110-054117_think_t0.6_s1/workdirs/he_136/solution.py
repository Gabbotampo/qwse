def largest_smallest_integers(lst):
    a = None  # largest negative
    b = None  # smallest positive
    for num in lst:
        if num < 0:
            if a is None or num > a:
                a = num
        elif num > 0:
            if b is None or num < b:
                b = num
    return (a, b)
