```python
import re
import math

class _Token:
    __slots__ = ('kind', 'val')
    def __init__(self, kind, val):
        self.kind = kind
        self.val = val
    def __repr__(self):
        return f'Token({self.kind!r}, {self.val!r})'

def tokenize(expr: str):
    s = expr.strip()
    if not s:
        raise ValueError('empty expression')
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
            continue
        if c == '(':
            tokens.append(_Token('LParen', '('))
            i += 1
            continue
        if c == ')':
            tokens.append(_Token('RParen', ')'))
            i += 1
            continue
        if c == '~':
            tokens.append(_Token('Neg', '~'))
            i += 1
            continue
        if c in '+-*^$':
            tokens.append(_Token('Op', c))
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(_Token('Num', int(s[i:j])))
            i = j
            continue
        raise ValueError(f'unknown character {c!r} at position {i}')
    return tokens

class _Parser:
    # Precedence levels (higher binds tighter). Right for $,^; left for *,+.
    # We implement Pratt parsing with a prefix and infix function per precedence.
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.n = len(tokens)

    def peek(self):
        if self.i < self.n:
            return self.tokens[self.i]
        return None

    def next(self):
        t = self.tokens[self.i]
        self.i += 1
        return t

    def expect(self, kind):
        t = self.peek()
        if t is None or t.kind != kind:
            raise ValueError(f'expected {kind} but got {t}')
        return self.next()

    # ---- precedence 3: $ and ^ (right associative) ----
    def p3(self):
        left = self.p4()
        while True:
            t = self.peek()
            if t is not None and t.kind == 'Op' and t.val in ('$', '^'):
                op = self.next().val
                right = self.p4()
                if op == '$':
                    left = left * right
                else:
                    # larger of a and b
                    left = max(left, right)
            else:
                break
        return left

    # ---- precedence 2: * (right associative) ----
    def p4(self):
        left = self.p5()
        while True:
            t = self.peek()
            if t is not None and t.kind == 'Op' and t.val == '*':
                self.next()
                right = self.p5()
                left = min(left, right)
            else:
                break
        return left

    # ---- precedence 1: + (left associative) ----
    def p5(self):
        left = self.p6()
        while True:
            t = self.peek()
            if t is not None and t.kind == 'Op' and t.val == '+':
                self.next()
                right = self.p6()
                if right == 0:
                    raise ZeroDivisionError('division by zero')
                # remainder of a / b with the sign of a
                left = a_mod_b(left, right)
            else:
                break
        return left

    # ---- unary prefix: ~ and primary ----
    def p6(self):
        t = self.peek()
        if t is None:
            raise ValueError('missing operand')
        if t.kind == 'Neg':
            self.next()
            return -self.p6()
        return self.primary()

    def primary(self):
        t = self.expect_any()
        if t.kind == 'Num':
            return t.val
        if t.kind == 'LParen':
            inner = self.p3()
            self.expect('RParen')
            return inner
        raise ValueError(f'unexpected token {t}')

    def expect_any(self):
        t = self.peek()
        if t is None:
            raise ValueError('missing operand')
        self.next()
        return t


def a_mod_b(a, b):
    # remainder of a / b with the sign of a: a - b * trunc(a / b)
    if b == 0:
        raise ZeroDivisionError('division by zero')
    q = math.trunc(a / b)
    return a - b * q


def evaluate(expr: str) -> int:
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError('empty expression')
    p = _Parser(tokens)
    result = p.p3()
    if p.i != len(tokens):
        raise ValueError(f'leftover token {p.tokens[p.i]}')
    return result
```