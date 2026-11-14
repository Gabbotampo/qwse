import re

def compare_one(a, b):
    """
    Create a function that takes integers, floats, or strings representing
    real numbers, and returns the larger variable in its given variable type.
    Return None if the values are equal.
    Note: If a real number is represented as a string, the floating point might be . or ,

    compare_one(1, 2.5) ➞ 2.5
    compare_one(1, "2,3") ➞ "2,3"
    compare_one("5,1", "6") ➞ "6"
    compare_one("1", 1) ➞ None
    """
    def parse_value(x):
        if isinstance(x, str):
            x = re.sub(',', '.', x)
            try:
                return float(x)
            except ValueError:
                return x
        return float(x)
    
    val_a = parse_value(a)
    val_b = parse_value(b)
    
    if val_a > val_b:
        return a
    elif val_b > val_a:
        return b
    else:
        return None
