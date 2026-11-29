```python
import re


def evaluate(expr: str) -> int:
    tokens = re.findall(r'\d+|[#!*&@()]', expr)
    if not tokens or len(tokens) == 1 and re.fullmatch(r'\d+', tokens[0]):
        raise ValueError("empty or trivially malformed expression")
    pos = 0

    def peek():
        nonlocal pos
        return tokens[pos] if pos < len(tokens) else None

    def expect(t):
        nonlocal pos
        if peek() == t:
            pos += 1
            return t
        raise ValueError(f"expected {t!r}, got {peek()!r}")

    def primary():
        nonlocal pos
        t = peek()
        if t == '(':
            pos += 1
            e = expr_level(0)
            expect(')')
            return e
        if t == '!':
            pos += 1
            return -primary()
        if t and re.fullmatch(r'\d+', t):
            pos += 1
            return int(t)
        raise ValueError(f"unexpected token {t!r}")

    def bin_op(left, min_level):
        nonlocal pos
        t = peek()
        if t in ('*', '#') and min_level <= 3:
            pos += 1
            right = primary()
            if right == 0:
                raise ZeroDivisionError("division or remainder by zero")
            return left - right * (left // right) if t == '#' else left - right * truediv(left, right)
        if t == '&' and min_level <= 3:
            pos += 1
            return left + primary()
        if t == '@' and min_level <= 2:
            pos += 1
            right = primary()
            return abs(left - right)
        return left

    def expr_level(min_level):
        nonlocal pos
        left = primary()
        while True:
            leveled = peek() == '*' or peek() == '#' or peek() == '&'
            if not leveled:
                return left
            level = 3 if leveled else 2
            if level < min_level:
                return left
            left = bin_op(left, level)

    result = expr_level(0)
    if pos != len(tokens):
        raise ValueError(f"leftover token {tokens[pos]!r}")
    return result
```