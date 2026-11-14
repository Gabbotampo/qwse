def change_base(x: int, base: int):
    """Change numerical base of input number x to base.
    return string representation after the conversion.
    base numbers are less than 10.
    """
    digits = "0123456789"
    if x == 0:
        return "0"
    result = []
    num = x
    while num > 0:
        num, remainder = divmod(num, base)
        result.append(digits[remainder])
    return ''.join(reversed(result))
