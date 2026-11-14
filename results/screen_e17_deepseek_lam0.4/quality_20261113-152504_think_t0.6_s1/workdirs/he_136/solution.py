def largest_smallest_integers(lst):
    negs = []
    pos = []
    for num in lst:
        if num < 0:
            negs.append(num)
        elif num > 0:
            pos.append(num)
    a = max(negs) if negs else None
    b = min(pos) if pos else None
    return (a, b)
