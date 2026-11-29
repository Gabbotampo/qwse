def evaluate(expr: str) -> int:
    # Tokenize
    tokens = []
    i = 0
    while i < len(expr):
        if expr[i].isspace():
            i += 1
            continue
        if expr[i].isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(('NUM', int(expr[i:j])))
            i = j
        elif expr[i] in '~()@+-$':
            tokens.append(('OP', expr[i]))
            i += 1
        else:
            raise ValueError(f"Unknown character: {expr[i]}")
    
    if not tokens:
        raise ValueError("Empty expression")
    
    # Parser state
    pos = 0
    
    def peek():
        if pos < len(tokens):
            return tokens[pos]
        return None
    
    def consume():
        nonlocal pos
        token = tokens[pos]
        pos += 1
        return token
    
    def parse_primary():
        nonlocal pos
        token = peek()
        if token is None:
            raise ValueError("Missing operand")
        
        if token[0] == 'NUM':
            consume()
            return token[1]
        elif token[0] == 'OP' and token[1] == '~':
            consume()
            val = parse_primary()
            return ~val
        elif token[0] == 'OP' and token[1] == '(':
            consume()
            val = parse_expression()
            token = peek()
            if token is None or token[0] != 'OP' or token[1] != ')':
                raise ValueError("Unbalanced parentheses")
            consume()
            return val
        else:
            raise ValueError(f"Unexpected token: {token}")
    
    def parse_level_3():
        nonlocal pos
        left = parse_primary()
        token = peek()
        if token and token[0] == 'OP' and token[1] in '-@+':
            op = consume()[1]
            right = parse_level_3() # Right associative
            if op == '-':
                return max(left, right)
            elif op == '@':
                return left + right
            elif op == '+':
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                return left % right
        return left
    
    def parse_level_1():
        nonlocal pos
        left = parse_level_3()
        token = peek()
        while token and token[0] == 'OP' and token[1] == '$':
            consume()
            right = parse_level_3()
            left = left - right
            token = peek()
        return left
    
    def parse_expression():
        nonlocal pos
        return parse_level_1()
    
    result = parse_expression()
    
    # Check for leftover tokens
    if pos < len(tokens):
        raise ValueError("Leftover token")
    
    return result
