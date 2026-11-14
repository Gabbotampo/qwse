from typing import Union, Optional

def compare_one(a: Union[int, float, str], b: Union[int, float, str]) -> Optional[Union[int, float, str]]:
    """
    Create a function that takes integers, floats, or strings representing
    real numbers, and returns the larger variable in its given variable type.
    Return None if the values are equal.
    Note: If a real number is represented as a string, the floating point might be . or ,
    """
    def parse_value(value: Union[int, float, str]) -> float:
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            value = value.replace(',', '.')
            return float(value)
        raise ValueError("Unsupported type")

    val_a = parse_value(a)
    val_b = parse_value(b)

    if val_a > val_b:
        return a
    elif val_b > val_a:
        return b
    else:
        return None
