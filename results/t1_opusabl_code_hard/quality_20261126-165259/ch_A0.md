```python
def evaluate(expr: str) -> int:
    """Evaluate a small integer expression language."""
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
    
    pos = [0]
    result = _parse_expr(tokens, pos)
    if pos[0] != len(tokens):
        raise ValueError("Leftover token")
    return result


def _tokenize(expr: str):
    """Tokenize the expression string into a list of tokens."""
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c == '(':
            tokens.append('(')
            i += 1
        elif c == ')':
            tokens.append(')')
            i += 1
        elif c == '~':
            tokens.append('~')
            i += 1
        elif c == '@':
            tokens.append('@')
            i += 1
        elif c == '+':
            tokens.append('+')
            i += 1
        elif c == '-':
            tokens.append('-')
            i += 1
        elif c == '$':
            tokens.append('$')
            i += 1
        elif c.isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        else:
            raise ValueError(f"Unknown character: {c}")
    return tokens


def _parse_expr(tokens, pos):
    """Parse the expression starting at pos[0]."""
    return _parse_level3(tokens, pos)


def _parse_level3(tokens, pos):
    """Parse level 3 operators: -, @, + (right-associative)."""
    left = _parse_level1(tokens, pos)
    
    while pos[0] < len(tokens) and tokens[pos[0]] in ('-', '@', '+'):
        op = tokens[pos[0]]
        pos[0] += 1
        right = _parse_level3(tokens, pos)  # right-associative
        if op == '-':
            left = max(left, right)
        elif op == '@':
            left = left + right
        elif op == '+':
            if right == 0:
                raise ZeroDivisionError("Division by zero")
            left = left - right * (left // right)
    
    return left


def _parse_level1(tokens, pos):
    """Parse level 1 operators: $ (left-associative)."""
    left = _parse_unary(tokens, pos)
    
    while pos[0] < len(tokens) and tokens[pos[0]] == '$':
        pos[0] += 1
        right = _parse_unary(tokens, pos)
        left = left - right
    
    return left


def _parse_unary(tokens, pos):
    """Parse unary ~ prefix operators."""
    while pos[0] < len(tokens) and tokens[pos[0]] == '~':
        pos[0] += 1
    
    if pos[0] >= len(tokens):
        raise ValueError("Missing operand")
    
    token = tokens[pos[0]]
    if token == '(':
        pos[0] += 1
        result = _parse_expr(tokens, pos)
        if pos[0] >= len(tokens) or tokens[pos[0]] != ')':
            raise ValueError("Unbalanced parentheses")
        pos[0] += 1
        return result
    elif isinstance(token, int):
        pos[0] += 1
        return token
    else:
        raise ValueError(f"Unexpected token: {token}")
```