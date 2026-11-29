def evaluate(expr: str) -> int:
    """Evaluate a small integer expression and return the result."""
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
    
    pos = [0]
    result = parse_expr(tokens, pos)
    
    if pos[0] < len(tokens):
        raise ValueError("Leftover token")
    
    return result


def tokenize(expr: str):
    """Tokenize the expression string into a list of tokens."""
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in '()!#%+/':
            tokens.append(c)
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


def parse_expr(tokens, pos):
    """Parse the expression starting at pos[0]."""
    return parse_plus(tokens, pos)


def parse_plus(tokens, pos):
    """Parse addition (level 1, left associative)."""
    left = parse_div(tokens, pos)
    while pos[0] < len(tokens) and tokens[pos[0]] == '+':
        pos[0] += 1
        right = parse_div(tokens, pos)
        left = left - right * (left // right if right != 0 else 0)
        # Actually, a + b = a - b * floor(a/b)
        # Let me redo this properly
        left = left - right * _floor_div(left, right)
    return left


def parse_div(tokens, pos):
    """Parse division (level 2, right associative)."""
    left = parse_mod(tokens, pos)
    if pos[0] < len(tokens) and tokens[pos[0]] == '/':
        pos[0] += 1
        right = parse_mod(tokens, pos)
        if right == 0:
            raise ZeroDivisionError("Division by zero")
        return left - right * _trunc_div(left, right)
    return left


def parse_mod(tokens, pos):
    """Parse modulo and hash (level 3, right associative)."""
    left = parse_unary(tokens, pos)
    while pos[0] < len(tokens) and tokens[pos[0]] in ('%', '#'):
        op = tokens[pos[0]]
        pos[0] += 1
        right = parse_mod(tokens, pos)  # right associative
        if op == '%':
            if right == 0:
                raise ZeroDivisionError("Modulo by zero")
            left = abs(left - right)
        elif op == '#':
            if right == 0:
                raise ZeroDivisionError("Division by zero")
            left = _trunc_div(left, right)
    return left


def parse_unary(tokens, pos):
    """Parse prefix negation (level 4, right associative)."""
    if pos[0] < len(tokens) and tokens[pos[0]] == '!':
        pos[0] += 1
        operand = parse_unary(tokens, pos)
        return -operand
    return parse_primary(tokens, pos)


def parse_primary(tokens, pos):
    """Parse a primary expression (number or parenthesized expression)."""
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


def _trunc_div(a, b):
    """Integer division truncated toward zero."""
    return int(a / b)


def _floor_div(a, b):
    """Floor division (toward negative infinity)."""
    if b == 0:
        raise ZeroDivisionError("Division by zero")
    return a // b
