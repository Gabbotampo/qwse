```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Operands: non-negative decimal integers
    ~: prefix negation, binds tighter than binary operators
    Parentheses: group as usual
    
    Binary operators (higher level binds tighter):
    $: a * b, level 3, right associative
    ^: max(a, b), level 3, right associative
    *: min(a, b), level 2, right associative
    +: remainder of a / b with sign of a, level 1, left associative
    
    ZeroDivisionError: zero divisor
    ValueError: malformed expression
    """
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    
    # Tokenize
    tokens = tokenize(expr)
    
    # Parse and evaluate
    pos = [0]  # mutable position
    result = parse_expr(tokens, pos)
    
    if pos[0] < len(tokens):
        raise ValueError(f"Leftover token: {tokens[pos[0]]}")
    
    return result


def tokenize(expr: str):
    """Tokenize the expression string into a list of tokens."""
    tokens = []
    i = 0
    n = len(expr)
    
    while i < n:
        c = expr[i]
        if c == ' ':
            i += 1
            continue
        elif c == '~':
            tokens.append('~')
            i += 1
        elif c == '(':
            tokens.append('(')
            i += 1
        elif c == ')':
            tokens.append(')')
            i += 1
        elif c == '$':
            tokens.append('$')
            i += 1
        elif c == '^':
            tokens.append('^')
            i += 1
        elif c == '*':
            tokens.append('*')
            i += 1
        elif c == '+':
            tokens.append('+')
            i += 1
        elif c.isdigit():
            # Parse multi-digit number
            j = i
            while j < n and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        else:
            raise ValueError(f"Unknown character: {c}")
    
    return tokens


def parse_expr(tokens, pos):
    """Parse the expression starting at pos[0]."""
    return parse_plus(tokens, pos)


def parse_plus(tokens, pos):
    """Parse '+' operations (level 1, left associative)."""
    left = parse_star(tokens, pos)
    
    while pos[0] < len(tokens) and tokens[pos[0]] == '+':
        pos[0] += 1
        right = parse_star(tokens, pos)
        left = remainder(left, right)
    
    return left


def parse_star(tokens, pos):
    """Parse '*' operations (level 2, right associative)."""
    left = parse_level3(tokens, pos)
    
    while pos[0] < len(tokens) and tokens[pos[0]] == '*':
        pos[0] += 1
        right = parse_level3(tokens, pos)
        left = min(left, right)
    
    return left


def parse_level3(tokens, pos):
    """Parse '$' and '^' operations (level 3, right associative)."""
    left = parse_unary(tokens, pos)
    
    while pos[0] < len(tokens) and tokens[pos[0]] in ('$', '^'):
        op = tokens[pos[0]]
        pos[0] += 1
        right = parse_level3(tokens, pos)  # right associative
        if op == '$':
            left = left * right
        else:  # '^'
            left = max(left, right)
    
    return left


def parse_unary(tokens, pos):
    """Parse prefix '~' and primary expressions."""
    if pos[0] < len(tokens) and tokens[pos[0]] == '~':
        pos[0] += 1
        operand = parse_unary(tokens, pos)
        return -operand
    
    return parse_primary(tokens, pos)


def parse_primary(tokens, pos):
    """Parse primary expressions: numbers and parenthesized expressions."""
    if pos[0] >= len(tokens):
        raise ValueError("Missing operand")
    
    token = tokens[pos[0]]
    
    if isinstance(token, int):
        pos[0] += 1
        return token
    elif token == '(':
        pos[0] += 1
        result = parse_expr(tokens, pos)
        if pos[0] >= len(tokens) or tokens[pos[0]] != ')':
            raise ValueError("Unbalanced parentheses")
        pos[0] += 1
        return result
    else:
        raise ValueError(f"Unexpected token: {token}")


def remainder(a, b):
    """Compute remainder of a / b with the sign of a."""
    if b == 0:
        raise ZeroDivisionError("Division by zero")
    # a - b * trunc(a / b)
    # Python's int division truncates toward zero
    q = int(a / b)  # truncation toward zero
    return a - b * q
```