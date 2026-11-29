```python
def evaluate(expr: str) -> int:
    """Evaluate a small integer expression language."""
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
        elif c in '!@#*&()':
            tokens.append((c, c))
            i += 1
        else:
            raise ValueError(f"unknown character: {c!r}")
    if not tokens:
        raise ValueError("empty expression")

    # ---- recursive descent parser ----
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else (None, None)

    def advance():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok

    def parse_at():
        nonlocal pos
        tok = peek()
        if tok[0] == '@':
            advance()
            a = parse_at()
            b = parse_at()
            return abs(a - b)
        return parse_mod()

    def parse_mod():
        left = parse_rem()
        while True:
            tok = peek()
            if tok[0] == '#':
                advance()
                right = parse_mod()
                left = left % right
            elif tok[0] == '*':
                advance()
                right = parse_mod()
                left = left - right * (left // right)
            else:
                break
        return left

    def parse_rem():
        left = parse_add()
        while True:
            tok = peek()
            if tok[0] == '&':
                advance()
                right = parse_rem()
                left = left + right
            else:
                break
        return left

    def parse_add():
        left = parse_unary()
        while True:
            tok = peek()
            if tok[0] == '#':
                advance()
                right = parse_unary()
                left = left % right
            elif tok[0] == '*':
                advance()
                right = parse_unary()
                left = left - right * (left // right)
            elif tok[0] == '&':
                advance()
                right = parse_unary()
                left = left + right
            else:
                break
        return left

    def parse_unary():
        tok = peek()
        if tok[0] == '!':
            advance()
            return parse_unary()
        if tok[0] == '(':
            advance()
            val = parse_add()
            if peek()[0] != ')':
                raise ValueError("missing closing parenthesis")
            advance()
            return val
        if tok[0] == 'num':
            advance()
            return tok[1]
        raise ValueError("expected operand")

    result = parse_add()
    if pos != len(tokens):
        raise ValueError("leftover token")
    return result
```