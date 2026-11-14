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
        return float(value)
    
    a_val = parse_value(a)
    b_val = parse_value(b)
    
    if a_val > b_val:
        return a
    elif b_val > a_val:
        return b
    else:
        return None
