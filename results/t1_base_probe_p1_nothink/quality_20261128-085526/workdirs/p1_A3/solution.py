def evaluate(expr: str) -> int:
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    
    # Tokenizer
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and expr[j].isdigit():
                j += 1
            tokens.append(('NUM', int(expr[i:j])))
            i = j
        elif c == '!':
            tokens.append(('OP', '!'))
            i += 1
        elif c == '(':
            tokens.append(('LPAREN', '('))
            i += 1
        elif c == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
        elif c == '/':
            tokens.append(('OP', '/'))
            i += 1
        elif c == '@':
            tokens.append(('OP', '@'))
            i += 1
        elif c == '-':
            tokens.append(('OP', '-'))
            i += 1
        elif c == '#':
            tokens.append(('OP', '#'))
            i += 1
        else:
            raise ValueError(f"Unknown character: {c}")
    
    if not tokens:
        raise ValueError("Empty expression")
    
    # Parser
    pos = 0
    
    def peek():
        if pos < len(tokens):
            return tokens[pos]
        return None
    
    def consume(expected_type=None, expected_value=None):
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("Missing operand")
        tok = tokens[pos]
        if expected_type and tok[0] != expected_type:
            raise ValueError(f"Expected {expected_type}, got {tok[0]}")
        if expected_value and tok[1] != expected_value:
            raise ValueError(f"Expected {expected_value}, got {tok[1]}")
        pos += 1
        return tok
    
    def parse_primary():
        nonlocal pos
        tok = peek()
        if tok is None:
            raise ValueError("Missing operand")
        
        if tok[0] == 'OP' and tok[1] == '!':
            consume()
            val = parse_primary()
            return -val
        
        if tok[0] == 'LPAREN':
            consume()
            val = parse_level3() # Start with level3 inside parens
            if peek() and peek()[0] == 'RPAREN':
                consume()
            else:
                raise ValueError("Unbalanced parentheses")
            return val
        
        if tok[0] == 'NUM':
            consume()
            return tok[1]
        
        raise ValueError("Malformed expression")
    
    def parse_level3():
        # Level 3: /, @, - (Right associative)
        left = parse_primary()
        
        while True:
            tok = peek()
            if tok and tok[0] == 'OP' and tok[1] in ('/', '@', '-'):
                op = consume()[1]
                # Right associative: parse right side recursively
                right = parse_level3()
                
                if op == '/':
                    if right == 0:
                        raise ZeroDivisionError("Division by zero")
                    left = abs(left - right)
                elif op == '@':
                    left = max(left, right)
                elif op == '-':
                    left = min(left, right)
            else:
                break
        return left
    
    def parse_level2():
        # Level 2: # (Right associative)
        left = parse_level3()
        
        while True:
            tok = peek()
            if tok and tok[0] == 'OP' and tok[1] == '#':
                consume()
                right = parse_level2() # Right associative
                
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # Floor division (towards negative infinity)
                left = left // right
            else:
                break
        return left
    
    result = parse_level2()
    
    # Check for leftover tokens
    if pos < len(tokens):
        raise ValueError("Leftover tokens")
        
    return result
