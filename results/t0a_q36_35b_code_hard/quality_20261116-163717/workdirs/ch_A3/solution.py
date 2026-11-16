def parse_expr(tokens):
    # expr -> term (('+' term)*)
    left = parse_term(tokens)
    while tokens and tokens[0] == '+':
        tokens.pop(0)
        right = parse_term(tokens)
        left = add_op(left, right)
    return left

def parse_term(tokens):
    # term -> factor (('/' factor)*)
    # But / is right associative.
    # a / b / c -> a / (b / c)
    # We can parse the first factor, then if next is /, parse the rest recursively?
    # Or use a loop that builds right.
    left = parse_factor(tokens)
    if tokens and tokens[0] == '/':
        tokens.pop(0)
        right = parse_term(tokens) # Recursively parse the rest as a term
        left = div_op(left, right)
    return left

def parse_factor(tokens):
    # factor -> high (('%' high) | ('#' high))*
    # % and # are same level, right associative.
    # a % b # c -> a % (b # c) ? Or (a % b) # c?
    # If same level and right associative, it groups right.
    # Let's parse the first high, then loop for % or #.
    left = parse_high(tokens)
    while tokens and tokens[0] in ('%', '#'):
        op = tokens.pop(0)
        right = parse_high(tokens)
        if op == '%':
            left = mod_op(left, right)
        else:
            left = hash_op(left, right)
    return left

def parse_high(tokens):
    # high -> ['!'] primary
    if tokens and tokens[0] == '!':
        tokens.pop(0)
        val = parse_primary(tokens)
        return -val
    return parse_primary(tokens)

def parse_primary(tokens):
    # primary -> INTEGER | '(' expr ')'
    if not tokens:
        raise ValueError("Missing operand")
    
    token = tokens.pop(0)
    
    if token == '(':
        val = parse_expr(tokens)
        if not tokens or tokens[0] != ')':
            raise ValueError("Unbalanced parentheses")
        tokens.pop(0) # consume ')'
        return val
    elif isinstance(token, int):
        return token
    else:
        raise ValueError(f"Unknown token: {token}")
