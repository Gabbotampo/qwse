def cycpattern_check(a , b):
    import re
    # Check if b is already a substring of a
    if b in a:
        return True
    # Generate all rotations of b
    rotations = [b[i:] + b[:i] for i in range(len(b))]
    # Check if any rotation is a substring of a
    for rot in rotations:
        if rot in a:
            return True
    return False
