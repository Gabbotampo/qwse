```python
import math
import re
from typing import List, Tuple


class Token:
    def __init__(self, kind: str, value: str):
        self.kind = kind
        self.value = value

    def __repr__(self):
        return f"Token({self.kind!r}, {self.value!r})"


def tokenize(expr: str) -> List[Token]:
    tokens: List[Token] = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c == ' ':
            i += 1
            continue
        if c == '(':
            tokens.append(Token('LParen', '('))
            i += 1
            continue
        if c == ')':
            tokens.append(Token('RParen', ')'))
            i += 1
            continue
        if c == '!':
            tokens.append(Token('Bang', '!'))
            i += 1
            continue
        if c in '+-*/%#':
            tokens.append(Token('Op', c))
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and expr[j].isdigit():
                j += 1
            tokens.append(Token('Num', expr[i:j]))
            i = j
            continue
        raise ValueError(f"Unknown character {c!r} at position {i}")
    return tokens


class Parser:
    """
    Precedence levels (higher binds tighter):
      Level 3: %  #  (right associative)
      Level 2: /    (right associative)
      Level 1: +    (left associative)

    We also handle prefix ! which binds tighter than every binary operator.
    """

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def parse(self) -> int:
        result = self.parse_expr(1)  # start at lowest precedence level
        if self.pos != len(self.tokens):
            raise ValueError(f"Leftover token: {self.peek()}")
        return result

    def parse_expr(self, min_level: int) -> int:
        """Parse an expression at the given minimum precedence level.
        min_level: 1 = +, 2 = /, 3 = %, #
        """
        left = self.parse_factor()

        while True:
            op = self.peek()
            if op is None:
                break
            if op.kind == 'Op':
                level = self.level_for(op.value)
                if level < min_level:
                    break
                if level == 1:
                    # left associative
                    self.advance()
                    right = self.parse_expr(level)
                    left = self.apply_op(op.value, left, right)
                else:
                    # right associative: parse the right operand at the same level
                    self.advance()
                    right = self.parse_expr(level)
                    left = self.apply_op(op.value, left, right)
            else:
                break
        return left

    def level_for(self, op: str) -> int:
        if op in ('%', '#'):
            return 3
        if op == '/':
            return 2
        if op == '+':
            return 1
        raise ValueError(f"Unknown operator {op!r}")

    def parse_factor(self) -> int:
        """Parse a factor: handles prefix ! and primary (numbers, parens)."""
        if self.peek() is None:
            raise ValueError("Missing operand")
        if self.peek().kind == 'Bang':
            self.advance()
            operand = self.parse_factor()
            if operand < 0:
                raise ValueError("Negative exponent")
            return -operand
        return self.parse_primary()

    def parse_primary(self) -> int:
        t = self.peek()
        if t is None:
            raise ValueError("Missing operand")
        if t.kind == 'Num':
            self.advance()
            return int(t.value)
        if t.kind == 'LParen':
            self.advance()
            expr = self.parse_expr(1)
            close = self.peek()
            if close is None or close.kind != 'RParen':
                raise ValueError("Unbalanced parentheses")
            self.advance()
            return expr
        if t.kind == 'Op':
            # unary operator without operand
            raise ValueError("Missing operand")
        raise ValueError(f"Unexpected token {t}")

    def apply_op(self, op: str, a: int, b: int) -> int:
        if op == '%':
            if b == 0:
                raise ZeroDivisionError("division by zero")
            return abs(a - b * math.trunc(a / b))
        if op == '#':
            if b == 0:
                raise ZeroDivisionError("division by zero")
            return math.trunc(a / b)
        if op == '/':
            if b == 0:
                raise ZeroDivisionError("division by zero")
            return a - b * math.trunc(a / b)
        if op == '+':
            if b == 0:
                raise ZeroDivisionError("division by zero")
            return a - b * math.floor(a / b)
        raise ValueError(f"Unknown operator {op!r}")


def evaluate(expr: str) -> int:
    if expr is None:
        raise ValueError("Empty expression")
    expr = expr.strip()
    if not expr:
        raise ValueError("Empty expression")
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
    parser = Parser(tokens)
    return parser.parse()
```