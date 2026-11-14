def cycpattern_check(a , b):
    import string
    
    def rotations(s):
        return [s[i:] + s[:i] for i in range(len(s))]
    
    for rot in rotations(b):
        if rot in a:
            return True
    return False
