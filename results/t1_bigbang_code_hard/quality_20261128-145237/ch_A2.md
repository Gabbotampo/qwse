```python
import re
import math

class _Token:
    __slots__ = ('kind','val')
    def __init__(self, kind, val):
        self.kind = kind
        self.val = val
    def __repr__(self):
        return f'Token({self.kind!r},{self.val!r})'

def tokenize(expr: str):
    s = expr.strip()
    if not s:
        raise ValueError('empty expression')
    i = 0
    n = len(s)
    toks = []
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
            continue
        if c == '(':
            toks.append(_Token('LParen', '('))
            i += 1
            continue
        if c == ')':
            toks.append(_Token('RParen', ')'))
            i += 1
            continue
        if c == '~':
            toks.append(_Token('Neg', '~'))
            i += 1
            continue
        if c in '+-*/$':
            toks.append(_Token('Op', c))
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            toks.append(_Token('Num', int(s[i:j])))
            i = j
            continue
        raise ValueError(f'unknown character {c!r} at position {i}')
    return toks

class Parser:
    # Precedence levels (higher number = tighter binding):
    #   level 3: +
    #   level 2: /  -   (right associative)
    #   level 1: $    (right associative)
    # unary ~ binds tighter than every binary operator
    def __init__(self, toks):
        self.toks = toks
        self.i = 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def advance(self):
        t = self.toks[self.i]
        self.i += 1
        return t

    def expect(self, kind):
        t = self.peek()
        if t is None or t.kind != kind:
            raise ValueError(f'expected {kind} but got {t}')
        return self.advance()

    def parse(self):
        node = self.parse_expr(0)
        if self.i != len(self.toks):
            raise ValueError('leftover token')
        return node

    # expr -> additive
    def parse_expr(self, min_prec):
        node = self.parse_unary()
        while True:
            t = self.peek()
            if t is None or t.kind != 'Op':
                break
            op = t.val
            # find precedence of this operator
            prec = self._prec(op)
            if prec < min_prec:
                break
            # right associative: parse rhs with same prec (not prec+1)
            self.advance()
            rhs = self.parse_expr(prec)
            node = ('bin', op, node, rhs)
        return node

    def parse_unary(self):
        t = self.peek()
        if t is None:
            raise ValueError('missing operand')
        if t.kind == 'Neg':
            self.advance()
            return ('neg', self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        t = self.peek()
        if t is None:
            raise ValueError('missing operand')
        if t.kind == 'Num':
            self.advance()
            return ('num', t.val)
        if t.kind == 'LParen':
            self.advance()
            node = self.parse_expr(0)
            self.expect('RParen')
            return node
        raise ValueError(f'unexpected token {t}')

    @staticmethod
    def _prec(op):
        if op == '+':
            return 3
        if op in '/-':
            return 2
        if op == '$':
            return 1
        raise ValueError(f'unknown operator {op!r}')

def evaluate(expr: str) -> int:
    toks = tokenize(expr)
    if not toks:
        raise ValueError('empty expression')
    tree = Parser(toks).parse()
    return _eval(tree)

def _eval(node):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'neg':
        return -_eval(node[1])
    if kind == 'bin':
        _, op, a, b = node
        av = _eval(a)
        bv = _eval(b)
        if op == '+':
            return max(av, bv)
        if op == '-':
            return av + bv
        if op == '/':
            if bv == 0:
                raise ZeroDivisionError('division by zero')
            # rounded towards negative infinity
            return math.floor(av / bv)
        if op == '$':
            return abs(av - bv)
        raise ValueError(f'unknown operator {op!r}')
    raise ValueError('malformed expression')
```