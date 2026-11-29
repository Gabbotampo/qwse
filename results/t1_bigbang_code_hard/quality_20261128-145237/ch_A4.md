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
    i = 0
    tokens: List[Token] = []
    while i < len(expr):
        c = expr[i]
        if c == ' ':
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(Token('NUM', expr[i:j]))
            i = j
            continue
        if c in '#*-&@()!':
            tokens.append(Token(c, c))
            i += 1
            continue
        raise ValueError(f"Unknown character {c!r} at position {i}")
    return tokens


class Parser:
    """
    Precedence levels (higher binds tighter):
      3: # * &  (left associative)
      2: @      (right associative)
      1: !      (prefix, binds tighter than every binary operator)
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

    def expect(self, kind: str) -> Token:
        t = self.peek()
        if t is None or t.kind != kind:
            raise ValueError(f"Expected {kind!r}, got {t!r}")
        return self.advance()

    def parse(self) -> int:
        result = self.parse_expr(2)  # start at level 2 (lowest binary level)
        if self.pos != len(self.tokens):
            raise ValueError(f"Leftover token: {self.peek()!r}")
        return result

    def parse_expr(self, min_level: int) -> int:
        """Parse a left-associative expression at or above min_level."""
        # parse a single primary (handles prefix ! and @ right-associative)
        left = self.parse_primary()

        # now consume operators at level >= min_level
        while True:
            t = self.peek()
            if t is None or t.kind not in '#*-&@' or self.level_of(t.kind) < min_level:
                break
            op = self.advance()
            if op.kind == '@':
                # right associative: parse right side at level below @ (i.e., min_level-1)
                right = self.parse_expr(min_level - 1)
                left = self.abs_diff(left, right)
            else:
                right = self.parse_expr(self.level_of(op.kind))
                left = self.apply_op(op.kind, left, right)
        return left

    def level_of(self, op: str) -> int:
        if op in '#*-&':
            return 3
        if op == '@':
            return 2
        raise ValueError(f"Unknown operator {op!r}")

    def parse_primary(self) -> int:
        t = self.peek()
        if t is None:
            raise ValueError("Missing operand")
        if t.kind == '!':
            self.advance()
            return self.parse_primary()  # !!3 -> 3
        if t.kind == '(':
            self.advance()
            expr_val = self.parse_expr(1)  # parse inside parens at level 1 (lowest)
            self.expect(')')
            return expr_val
        if t.kind == 'NUM':
            self.advance()
            return int(t.value)
        raise ValueError(f"Unexpected token {t!r}")

    def apply_op(self, op: str, a: int, b: int) -> int:
        if op == '#':
            if b == 0:
                raise ZeroDivisionError("division by zero")
            return a - b * math.floor(a / b)
        if op == '*':
            if b == 0:
                raise ZeroDivisionError("division by zero")
            return a - b * math.trunc(a / b)
        if op == '&':
            return a + b
        raise ValueError(f"Unknown operator {op!r}")

    def abs_diff(self, a: int, b: int) -> int:
        return abs(a - b)


def evaluate(expr: str) -> int:
    if expr is None:
        raise ValueError("Expression is None")
    if len(expr.strip()) == 0:
        raise ValueError("Empty expression")
    tokens = tokenize(expr)
    if len(tokens) == 0:
        raise ValueError("Empty expression")
    parser = Parser(tokens)
    return parser.parse()
```