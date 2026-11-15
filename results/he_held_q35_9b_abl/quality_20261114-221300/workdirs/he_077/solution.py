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
    # Calculate the cube root using round to handle floating point precision
    root = round(abs(a) ** (1/3))
    
    # Check if the cubed root equals the original number (accounting for sign)
    return (root ** 3) == abs(a)
