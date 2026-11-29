```python
import math

def evaluate(expr: str) -> int:
    # ---- tokenizer ----
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c.isdigit():
            j = i
            while j < n and expr[j].isdigit():
                j += 1
            tokens.append(('num', int(expr[i:j])))
            i = j
        elif c in '%/+#()!':
            tokens.append(('op', c))
            i += 1
        else:
            raise ValueError(f"unknown character: {c!r}")
    if not tokens:
        raise ValueError("empty expression")

    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else (None, None)

    def advance():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok

    def parse_expr():
        return parse_add()

    def parse_add():
        left = parse_div()
        while peek() == ('op', '+'):
            advance()
            right = parse_div()
            left = add(left, right)
        return left

    def parse_div():
        left = parse_mod()
        while peek() == ('op', '/'):
            advance()
            right = parse_mod()
            left = div(left, right)
        return left

    def parse_mod():
        left = parse_primary()
        while peek()[0] == 'op' and peek()[1] in '%#':
            op = advance()[1]
            right = parse_primary()
            if op == '%':
                left = abs(left - right)
            else:
                left = floordiv(left, right)
        return left

    def parse_primary():
        tok = peek()
        if tok == ('op', '('):
            advance()
            val = parse_expr()
            if peek() != ('op', ')'):
                raise ValueError("missing closing parenthesis")
            advance()
            return val
        if tok == ('op', '!'):
            advance()
            return -parse_primary()
        if tok[0] == 'num':
            advance()
            return tok[1]
        raise ValueError("expected operand or '('")

    result = parse_expr()
    if pos != len(tokens):
        raise ValueError("leftover tokens")
    return result

def add(a, b):
    q = math.floor_divide(a, b)
    return a - b * q

def div(a, b):
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = math.trunc(a / b)
    return a - b * q

def floordiv(a, b):
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return math.floor_divide(a, b)
```