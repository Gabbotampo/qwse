```python
def evaluate(expr: str) -> int:
    s = expr
    n = len(s)
    pos = 0

    def skip():
        nonlocal pos
        while pos < n and s[pos].isspace():
            pos += 1

    def trunc_div(a, b):
        if b == 0:
            raise ZeroDivisionError("division by zero")
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q

    def rem_sign_a(a, b):
        if b == 0:
            raise ZeroDivisionError("division by zero")
        return a - b * trunc_div(a, b)

    def rem_sign_b(a, b):
        if b == 0:
            raise ZeroDivisionError("division by zero")
        return a - b * (a // b)

    def parse_primary():
        skip()
        if pos >= n:
            raise ValueError("missing operand")
        c = s[pos]
        if c == '(':
            pos += 1
            val = parse_expr()
            skip()
            if pos >= n or s[pos] != ')':
                raise ValueError("expected ')'")
            pos += 1
            return val
        if '0' <= c <= '9':
            start = pos
            while pos < n and '0' <= s[pos] <= '9':
                pos += 1
            return int(s[start:pos])
        raise ValueError("unknown character")

    def parse_unary():
        skip()
        if pos < n and s[pos] == '!':
            pos += 1
            return -parse_unary()
        return parse_primary()

    def parse_mod():
        left = parse_unary()
        while True:
            skip()
            if pos < n and s[pos] in '%#':
                op = s[pos]
                pos += 1
                right = parse_mod()
                if op == '%':
                    left = abs(left - right)
                else:
                    left = trunc_div(left, right)
            else:
                return left

    def parse_div():
        left = parse_mod()
        while True:
            skip()
            if pos < n and s[pos] == '/':
                pos += 1
                right = parse_div()
                left = rem_sign_a(left, right)
            else:
                return left

   