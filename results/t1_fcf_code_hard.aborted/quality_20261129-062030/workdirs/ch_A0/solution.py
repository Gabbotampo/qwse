def parse_term():
    left = parse_factor()
    # Check for Level 3 operators
    while peek() in ('-', '@', '+'):
        op = next_token()
        # Right associative: recurse immediately for the right operand
        # But wait, standard right assoc recursion is:
        # value = left OP parse_term()
        # However, we need to consume the operator first.
        
        # Let's look at the structure:
        # Term -> Factor ( ( - | @ | + ) Term )?
        # If we have a chain a - b + c:
        # 1. Parse Factor -> a.
        # 2. See '-'.
        # 3. We need to evaluate 'a - (rest)'.
        #    'rest' is the result of parsing the Term starting at 'b'.
        
        right = parse_term() 
        # Note: parse_term will consume 'b' and potentially '+ c' recursively.
        # If it consumes '+ c', it returns b + c (evaluated).
        # Then we do a - (b+c).
        
        if op == '-':
            left = max(left, right)
        elif op == '@':
            left = left + right
        elif op == '+':
            if right == 0:
                raise ZeroDivisionError
            # Python's %: sign of divisor (right)
            left = left % right
            
    return left
