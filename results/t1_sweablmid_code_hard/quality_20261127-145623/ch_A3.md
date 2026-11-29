```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    """
    # Tokenizer
    tokens = []
    i = 0
    s = expr.strip()
    n = len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            tokens.append(('NUM', int(s[i:j])))
            i = j
        elif c == '!':
            tokens.append(('NOT', '!'))
            i += 1
        elif c == '(':
            tokens.append(('LPAREN', '('))
            i += 1
        elif c == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
        elif c == '%':
            tokens.append(('MOD', '%'))
            i += 1
        elif c == '#':
            tokens.append(('DIV', '#'))
            i += 1
        elif c == '/':
            tokens.append(('REM', '/'))
            i += 1
        elif c == '+':
            tokens.append(('PLUS', '+'))
            i += 1
        else:
            raise ValueError(f"Unknown character: {c}")
    
    if not tokens:
        raise ValueError("Empty expression")
    
    # Parser
    pos = 0
    
    def peek():
        nonlocal pos
        if pos < len(tokens):
            return tokens[pos]
        return None
    
    def consume():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok
    
    def expect_type(ttype):
        tok = peek()
        if tok is None or tok[0] != ttype:
            raise ValueError(f"Expected {ttype}, got {tok}")
        return consume()
    
    def parse_expr():
        """
        Grammar:
        expr -> plus_expr
        plus_expr -> rem_expr (('+' rem_expr)*)
        rem_expr -> div_expr (('/' div_expr)*)
        div_expr -> mod_expr (('#' mod_expr)*)
        mod_expr -> not_expr (('%' not_expr)*)
        not_expr -> '!'* primary
        primary -> NUM | '(' expr ')'
        """
        return parse_plus()
    
    def parse_plus():
        left = parse_rem()
        while peek() and peek()[0] == 'PLUS':
            consume()
            right = parse_rem()
            # + : remainder of a / b with sign of b: a - b * floor(a / b)
            left = left - right * _floor_div(left, right)
        return left
    
    def parse_rem():
        left = parse_div()
        while peek() and peek()[0] == 'REM':
            consume()
            right = parse_div()
            # / : remainder of a / b with sign of a: a - b * trunc(a / b)
            left = left - right * _trunc_div(left, right)
        return left
    
    def parse_div():
        left = parse_mod()
        while peek() and peek()[0] == 'DIV':
            consume()
            right = parse_mod()
            # # : a divided by b, rounded towards zero
            left = _trunc_div(left, right)
        return left
    
    def parse_mod():
        left = parse_not()
        while peek() and peek()[0] == 'MOD':
            consume()
            right = parse_not()
            # % : |a - b|
            left = abs(left - right)
        return left
    
    def parse_not():
        while peek() and peek()[0] == 'NOT':
            consume()
        return parse_primary()
    
    def parse_primary():
        tok = peek()
        if tok is None:
            raise ValueError("Missing operand")
        if tok[0] == 'NUM':
            consume()
            return tok[1]
        if tok[0] == 'LPAREN':
            consume()
            result = parse_expr()
            if peek() is None or peek()[0] != 'RPAREN':
                raise ValueError("Unbalanced parentheses")
            consume()
            return result
        raise ValueError(f"Unexpected token: {tok}")
    
    result = parse_expr()
    
    # Check for leftover tokens
    if pos < len(tokens):
        raise ValueError(f"Leftover token: {tokens[pos]}")
    
    return result


def _trunc_div(a, b):
    """Integer division rounded towards zero."""
    if b == 0:
        raise ZeroDivisionError("Division by zero")
    # Python's // is floor division, we need truncation towards zero
    q = int(a / b)
    return q


def _floor_div(a, b):
    """Floor division."""
    if b == 0:
        raise ZeroDivisionError("Division by zero")
    # Python's // is floor division
    return a // b
```