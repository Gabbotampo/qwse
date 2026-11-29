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
        if c in '+-@$/':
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

class Parser:
    # grammar:
    # expr   -> term (('+' | '-' | '@' | '$') expr)?   # but precedence levels
    # Actually we need to handle precedence and right/left associativity.
    # Levels (higher binds tighter):
    #   level 3 (right assoc): @, +, -  (these are binary)
    #   level 1 (left assoc):  $
    # Wait the table says level 3 for -, @, + and level 1 for $.
    # "a higher level binds tighter" -> level 3 tighter than level 1.
    # So $ is lowest precedence.
    # Right associativity for level 3 operators.
    # Left associativity for $.
    #
    # We also have unary ~ prefix binding tighter than every binary operator.
    # And parentheses.
    #
    # Let's define precedence:
    #   $ : precedence 1 (left assoc)
    #   @, +, - : precedence 3 (right assoc)
    #
    # expr -> dollar_expr
    # dollar_expr -> at_expr ('$' at_expr)*   # left assoc
    # at_expr -> plus_expr (('+' | '-' | '@') plus_expr)?  # right assoc
    # plus_expr -> minus_expr? ... hmm need to be careful with right assoc.
    #
    # For right associative operators of same precedence, we parse as:
    #   at_expr -> primary (('+' | '-' | '@') at_expr)?
    # But that makes them right associative. However we also need to handle
    # that they are binary. Let's define:
    #
    # expr -> dollar_expr
    # dollar_expr -> at_expr (('$' at_expr)*)   # left assoc, so left-to-right
    # at_expr -> plus_expr (('+' | '-' | '@') plus_expr)?  # right assoc
    # Wait, for right assoc, a + b + c should be a + (b + c).
    # The recursive form expr -> primary op expr (right assoc) gives that.
    # But we need to combine with left assoc $.
    #
    # Let's do:
    # expr -> dollar_expr
    # dollar_expr -> at_expr (('$' at_expr)*)   # left assoc
    # at_expr -> minus_expr (('+' | '-' | '@') at_expr)?  # right assoc
    # minus_expr -> primary? No, these are all binary.
    #
    # Actually let's think again. The operators @, +, - are all level 3 right assoc.
    # $ is level 1 left assoc.
    # So:
    # expr -> low_expr
    # low_expr -> mid_expr (('$' mid_expr)*)   # left assoc
    # mid_expr -> high_expr (('+' | '-' | '@') high_expr)?  # right assoc
    # high_expr -> unary
    # unary -> '~' unary | primary
    # primary -> NUM | '(' expr ')'
    #
    # For right assoc mid_expr: a @ b + c - d
    # This parses as a @ (b + (c - d))? Let's check.
    # mid_expr -> high_expr (('+' | '-' | '@') high_expr)?
    # The recursive form: mid_expr -> high_expr op mid_expr (right assoc)
    # So a @ b + c - d -> a @ (b + (c - d))? Wait, the first op is @, then we
    # recursively parse the rest: b + c - d -> b + (c - d). Yes.
    # But the grammar mid_expr -> high_expr (('+' | '-' | '@') high_expr)?
    # with right recursion: mid_expr -> high_expr | high_expr op mid_expr
    # This gives right associativity. Good.
    #
    # For left assoc $: low_expr -> mid_expr (('$' mid_expr)*
    # This gives left-to-right: a $ b $ c -> (a $ b) $ c. Good.
    #
    # Now unary ~ binds tighter than every binary operator.
    # So high_expr -> unary, and unary -> '~' unary | primary.
    # This makes ~ bind tighter than all binary ops. Good.
    #
    # Let's implement this.

    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def peek(self):
        if self.i < len(self.tokens):
            return self.tokens[self.i]
        return None

    def advance(self):
        t = self.tokens[self.i]
        self.i += 1
        return t

    def expect(self, kind, val=None):
        t = self.peek()
        if t is None or t.kind != kind or (val is not None and t.val != val):
            raise ValueError(f'expected {kind} {val} but got {t}')
        self.advance()
        return t

    def parse(self):
        val = self.low_expr()
        if self.i != len(self.tokens):
            raise ValueError(f'unparsed token: {self.tokens[self.i]}')
        return val

    def low_expr(self):
        # $ left assoc
        val = self.mid_expr()
        while self.peek() is not None and self.peek().kind == 'Op' and self.peek().val == '$':
            self.advance()  # consume $
            right = self.mid_expr()
            val = self._apply_op('$', val, right)
        return val

    def mid_expr(self):
        # @, +, - right assoc
        val = self.high_expr()
        # right associative: peek at op, if yes, consume and parse rest as mid_expr
        while self.peek() is not None and self.peek().kind == 'Op' and self.peek().val in '+-@':
            op = self.advance().val
            right = self.mid_expr()
            val = self._apply_op(op, val, right)
        return val

    def high_expr(self):
        # unary ~
        return self.unary()

    def unary(self):
        if self.peek() is not None and self.peek().kind == 'Neg':
            self.advance()
            return -self.unary()
        return self.primary()

    def primary(self):
        t = self.peek()
        if t is None:
            raise ValueError('missing operand')
        if t.kind == 'Num':
            self.advance()
            return t.val
        if t.kind == 'LParen':
            self.advance()
            val = self.parse()
            self.expect('RParen', ')')
            return val
        if t.kind == 'Op' and t.val in '+-@$/':
            # missing operand before binary op
            raise ValueError(f'missing operand before {t.val}')
        raise ValueError(f'unexpected token {t}')

    def _apply_op(self, op, a, b):
        if op == '$':
            return a - b
        if op == '@':
            return a + b
        if op == '+':
            # remainder of a / b with sign of b
            if b == 0:
                raise ZeroDivisionError('division by zero')
            return a - b * math.floor(a / b)
        if op == '-':
            return max(a, b)
        raise ValueError(f'unknown operator {op}')

def evaluate(expr: str) -> int:
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError('empty expression')
    parser = Parser(tokens)
    return parser.parse()
```