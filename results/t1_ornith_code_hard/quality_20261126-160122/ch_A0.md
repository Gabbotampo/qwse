```python
import math


def evaluate(expr: str) -> int:
    """Evaluate a small integer expression language."""
    if expr is None:
        raise ValueError("expression is None")
    if not isinstance(expr, str):
        raise ValueError("expression is not a string")

    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")

    parser = _Parser(tokens)
    result = parser.parse_expression(0)
    if parser.pos != len(parser.tokens):
        raise ValueError("leftover token")
    return result


def _tokenize(expr: str):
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
            tokens.append(("num", int(expr[i:j])))
            i = j
        elif c in "+-@$~()":
            tokens.append((c, c))
            i += 1
        else:
            raise ValueError("unknown character: %r" % c)
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_expression(self, min_level):
        left = self.parse_unary()
        while True:
            tok = self.peek()
            if tok is None or tok[0] not in "+-@$" or tok[0] == "~":
                break
            op = tok[0]
            level = _LEVEL[op]
            if level < min_level:
                break
            self.advance()
            right = self.parse_expression(level if _ASSOC[op] == "left" else level + 1)
            left = _apply(op, left, right)
        return left

    def parse_unary(self):
        tok = self.peek()
        if tok is not None and tok[0] == "~":
            self.advance()
            return -self.parse_unary()
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("missing operand")
        kind, val = tok
        if kind == "num":
            self.advance()
            return val
        if kind == "(":
            self.advance()
            value = self.parse_expression(0)
            close = self.peek()
            if close is None or close[0] != ")":
                raise ValueError("unbalanced parentheses")
            self.advance()
            return value
        if kind in "+-@$":
            raise ValueError("missing operand before %r" % kind)
        if kind == ")":
            raise ValueError("unbalanced parentheses")
        raise ValueError("unexpected token: %r" % kind)


def _apply(op, a, b):
    if op == "-":
        return max(a, b)
    if op == "@":
        return a + b
    if op == "+":
        if b == 0:
            raise ZeroDivisionError("division by zero")
        return a - b * math.floor(a / b)
    if op == "$":
        return a - b
    raise ValueError("unknown operator: %r" % op)


_LEVEL = {"-": 3, "@": 3, "+": 3, "$": 1}
_ASSOC = {"-": "right", "@": "right", "+": "right", "$": "left"}
```