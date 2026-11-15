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
    def parse_value(val):
        if isinstance(val, str):
            # Replace comma with dot for parsing
            val_str = val.replace(',', '.')
            return float(val_str)
        else:
            return float(val)
    
    def get_original_type(val):
        if isinstance(val, str):
            return str
        elif isinstance(val, float):
            return float
        elif isinstance(val, int):
            return int
        else:
            return type(val)
    
    a_parsed = parse_value(a)
    b_parsed = parse_value(b)
    
    if a_parsed > b_parsed:
        return a
    elif b_parsed > a_parsed:
        return b
    else:
        return None
