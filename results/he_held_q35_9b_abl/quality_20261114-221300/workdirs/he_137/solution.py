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
    def parse(value):
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            # Replace comma with dot if present, handling both cases
            normalized = value.replace(',', '.')
            # Handle cases where there might be a dot or just a number
            try:
                return float(normalized)
            except ValueError:
                # Fallback for edge cases like "1." or ".5" which float handles,
                # but just in case of weird strings
                return float(normalized)
        return float(value)

    val_a = parse(a)
    val_b = parse(b)

    if val_a > val_b:
        return a
    elif val_b > val_a:
        return b
    else:
        return None
