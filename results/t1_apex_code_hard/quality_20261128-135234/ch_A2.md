```python
class _Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind, value=None, pos=0):
        self.kind = kind
        self.value = value
        self.pos = pos

    def __repr__(self):
        return f"Token({self.kind}, {self.value!r}, pos={self.pos})"


class _Lexer:
    """Turns the expression string into a stream of typed tokens."""

    def __init__(self, expr):
        self.expr = expr
        self.pos = 0

    def _peek(self):
        return self.expr[self.pos] if self.pos < len(self.expr) else None

    def _advance(self):
        self.pos += 1

    def _skip_space(self):
        while self._peek() == " ":
            self._advance()

    def _read_number(self):
        start = self.pos
        while self._peek() is not None and self._peek().isdigit():
            self._advance()
        if self.pos == start:
            raise ValueError("expected a number")
        return _Token("num", int(self.expr[start:self.pos]), start)

    def _read_operator(self):
        op = self._peek()
        self._advance()
        # '~' is a prefix negation operator, never a binary one.
        if op == "~":
            return _Token("prefix", op)
        if op in "+/-$":
            return _Token("bin", op)
        if op == "(":
            return _Token("lparen")
        if op == ")":
            return _Token("rparen")
        raise ValueError(f"unknown character {op!r}")

    def tokenize(self):
        tokens = []
        while True:
            self._skip_space()
            if self._peek() is None:
                break
            if self._peek().isdigit():
                tokens.append(self._read_number())
            else:
                tokens.append(self._read_operator())
        tokens.append(_Token("eof"))
        return tokens


class _Parser:
    """Recursive-descent parser.

    Grammar (levels increase with precedence):
        expr    := assignment ("|" assignment)*
        assignment := unary ("=" unary)*
        unary   := "-" unary | "+" unary | "~" unary | power
        power   := atom ("^" atom)*
        atom    := NUMBER | "(" expr ")"
        binary  := concat ("$" concat)*
        concat  := shift ("+" shift)*
        shift   := term ("-" term)*
        term    := factor ("/" factor)*
        factor  := unary ("*" unary)*
    """

    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0

    def _peek(self):
        return self.tokens[self.index]

    def _expect(self, kind, value=None):
        token = self._peek()
        if token.kind != kind or (value is not None and token.value != value):
            raise ValueError(f"expected {kind} {value!r}, got {token!r}")
        self._advance()
        return token

    def _advance(self):
        if self._peek().kind == "eof":
            raise ValueError("unexpected end of expression")
        self.index += 1

    def parse(self):
        result = self._expr()
        if self._peek().kind != "eof":
            raise ValueError(f"leftover token {self._peek()!r}")
        return result

    def _expr(self):
        """assignment := unary ("|" assignment)*"""
        result = self._assignment()
        while self._peek().value == "|":
            self._advance()
            rhs = self._assignment()
            result = self._apply(rhs, "|", result)
        return result

    def _assignment(self):
        """assignment := unary ("=" unary)*"""
        result = self._unary()
        while self._peek().value == "=":
            self._advance()
            rhs = self._unary()
            result = self._apply(rhs, "=", result)
        return result

    def _unary(self):
        """unary := "-" unary | "+" unary | "~" unary | power"""
        token = self._peek()
        if token.value in ("-", "+", "~"):
            self._advance()
            operand = self._unary()
            if token.value == "-":
                return -operand
            if token.value == "~":
                return ~operand
            return +operand
        return self._power()

    def _power(self):
        """power := atom ("^" atom)*"""
        base = self._atom()
        while self._peek().value == "^":
            self._advance()
            exponent = self._atom()
            if exponent < 0:
                raise ValueError("negative exponent")
            base = self._apply(exponent, "^", base)
        return base

    def _atom(self):
        """atom := NUMBER | "(" expr)"""
        token = self._peek()
        if token.kind == "num":
            self._advance()
            return token.value
        if token.value == "(":
            self._advance()
            result = self._expr()
            self._expect("rparen", ")")
            return result
        raise ValueError(f"expected operand, got {token!r}")

    def _binary(self, rule, level):
        """Left-associative binary operators at a given precedence level."""
        result = rule()
        while self._peek().kind == "bin" and self._peek().value in level:
            op = self._peek().value
            self._advance()
            rhs = rule()
            result = self._apply(rhs, op, result)
        return result

    def _concat(self):
        """concat := shift ("+" shift)*"""
        return self._binary(self._shift, {"+"})

    def _shift(self):
        """shift := term ("-" term)*"""
        return self._binary(self._term, {"-"})

    def _term(self):
        """term := factor ("/" factor)*"""
        return self._binary(self._factor, {"/"})

    def _factor(self):
        """factor := unary ("*" unary)*"""
        return self._binary(self._unary, {"*"})

    def _apply(self, rhs, op, lhs):
        """Evaluates lhs OP rhs, enforcing the operator's associativity."""
        if op == "|":
            return max(lhs, rhs)
        if op == "=":
            return rhs
        if op == "^":
            return lhs ** rhs
        if op == "+":
            return max(lhs, rhs)
        if op == "-":
            return lhs + rhs
        if op == "*":
            return lhs * rhs
        if op == "/":
            if rhs == 0:
                raise ZeroDivisionError("division by zero")
            return lhs // rhs
        if op == "$":
            return abs(lhs - rhs)
        raise ValueError(f"unknown operator {op!r}")


def evaluate(expr: str) -> int:
    """Parses and evaluates a small integer expression string."""
    if not expr or not expr.strip():
        raise ValueError("empty expression")
    tokens = _Lexer(expr).tokenize()
    return _Parser(tokens).parse()
```