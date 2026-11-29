def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Operators:
    - ~: prefix negation (highest precedence)
    - $: multiply (level 3, right associative)
    - ^: larger of a and b (level 3, right associative)
    - *: smaller of a and b (level 2, right associative)
    - +: remainder of a / b with sign of a (level 1, left associative)
    
    Raises:
        ZeroDivisionError: If divisor is zero.
        ValueError: If the expression is malformed.
    """
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    
    # Tokenize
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
        elif c in '~$^*+()':
            tokens.append(('OP', c))
            i += 1
        else:
            raise ValueError(f"Unknown character: {c}")
    
    if not tokens:
        raise ValueError("Empty expression")
    
    pos = 0
    
    def peek():
        nonlocal pos
        if pos < len(tokens):
            return tokens[pos]
        return None
    
    def consume():
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("Unexpected end of expression")
        token = tokens[pos]
        pos += 1
        return token
    
    def parse_expr():
        """Level 1: + (left associative)"""
        left = parse_mul()
        while True:
            tok = peek()
            if tok and tok[0] == 'OP' and tok[1] == '+':
                consume()
                right = parse_mul()
                # a + b = remainder of a / b with sign of a
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # Python's % operator already does this: a % b has sign of a
                left = left % right
            else:
                break
        return left

    def parse_mul():
        """Level 2: * (right associative)"""
        left = parse_power()
        while True:
            tok = peek()
            if tok and tok[0] == 'OP' and tok[1] == '*':
                consume()
                # Right associative: a * b = smaller(a, b)
                # We need to parse the right side recursively
                right = parse_power()
                left = min(left, right)
            else:
                break
        return left

    def parse_power():
        """Level 3: $ and ^ (right associative)"""
        left = parse_unary()
        while True:
            tok = peek()
            if tok and tok[0] == 'OP' and tok[1] in ('$', '^'):
                op = consume()[1]
                # Right associative: parse right side recursively
                right = parse_power()
                if op == '$':
                    left = left * right
                elif op == '^':
                    left = max(left, right)
            else:
                break
        return left

    def parse_unary():
        """Prefix ~ and base cases"""
        tok = peek()
        if tok and tok[0] == 'OP' and tok[1] == '~':
            consume()
            operand = parse_unary()
            return -operand
        
        # Base case: number or parenthesized expression
        tok = peek()
        if tok is None:
            raise ValueError("Missing operand")
        
        if tok[0] == 'NUM':
            consume()
            return tok[1]
        
        if tok[0] == 'OP' and tok[1] == '(':
            consume()
            result = parse_expr()
            tok = peek()
            if tok is None or tok[0] != 'OP' or tok[1] != ')':
                raise ValueError("Unbalanced parentheses")
            consume()
            return result
        
        raise ValueError("Malformed expression")

    result = parse_expr()
    
    # Check for leftover tokens
    if pos < len(tokens):
        raise ValueError("Leftover tokens")
    
    return result
