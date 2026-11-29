```python
def evaluate(expr: str) -> int:
    """Evaluate a small integer expression language."""

    def tokenize(s):
        tokens = []
        i = 0
        n = len(s)
        while i < n:
            c = s[i]
            if c.isspace():
                i += 1
            elif c.isdigit():
                j = i
                while j < n and s[j].isdigit():
                    j += 1
                tokens.append(('num', int(s[i:j])))
                i = j
            elif c in '+-*/^$~()':
                tokens.append((c, c))
                i += 1
            else:
                raise ValueError(f"unknown character: {c!r}")
        return tokens

    def parse(tokens):
        pos = 0

        def peek():
            return tokens[pos] if pos < len(tokens) else (None, None)

        def advance():
            nonlocal pos
            tok = tokens[pos]
            pos += 1
            return tok

        def parse_expr():
            return parse_plus()

        def parse_plus():
            left = parse_mul()
            while True:
                tok = peek()
                if tok[0] == '+':
                    advance()
                    right = parse_mul()
                    a, b = left, right
                    if b == 0:
                        raise ZeroDivisionError("division by zero")
                    left = a - b * (a // b if a * b >= 0 else (a - (-a) // b - 1) if b < 0 else (a - a // (-b) - 1) if a < 0 else a // b)
                else:
                    break
            return left

        def parse_mul():
            left = parse_pow()
            while True:
                tok = peek()
                if tok[0] == '*':
                    advance()
                    right = parse_pow()
                    left = min(left, right)
                else:
                    break
            return left

        def parse_pow():
            left = parse_bitor()
            tok = peek()
            if tok[0] == '^':
                advance()
                right = parse_pow()
                if right < 0:
                    raise ValueError("negative exponent")
                left = max(left, right)
            return left

        def parse_bitor():
            left = parse_unary()
            tok = peek()
            if tok[0] == '$':
                advance()
                right = parse_bitor()
                left = left * right
            return left

        def parse_unary():
            tok = peek()
            if tok[0] == '~':
                advance()
                return -parse_unary()
            if tok[0] == '(':
                advance()
                val = parse_expr()
                if peek()[0] != ')':
                    raise ValueError("unbalanced parentheses")
                advance()
                return val
            if tok[0] == 'num':
                advance()
                return tok[1]
            raise ValueError("missing operand")

        result = parse_expr()
        if pos != len(tokens):
            raise ValueError("leftover token")
        return result

    if not expr or not expr.strip():
        raise ValueError("empty expression")
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")
    return parse(tokens)
```