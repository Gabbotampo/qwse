def iscube(a):
    '''
    Write a function that takes an integer a and returns True 
    if this ingeger is a cube of some integer number.
    Note: you may assume the input is always valid.
    Examples:
    iscube(1) ==> True
    iscube(2) ==> False
    iscube(-1) ==> True
    iscube(64) ==> True
    iscube(0) ==> True
    iscube(180) ==> False
    '''
    if a == 0:
        return True
    
    # Determine the sign
    if a < 0:
        # For negative numbers, cube root will be negative
        # Cube root of -8 is -2, so we check if (-2)^3 = -8
        root = round(abs(a) ** (1/3))
        # Check both root and root+1 due to floating point precision
        for r in [root - 1, root, root + 1]:
            if r ** 3 == abs(a):
                return True
        return False
    else:
        root = round(a ** (1/3))
        for r in [root - 1, root, root + 1]:
            if r ** 3 == a:
                return True
        return False
