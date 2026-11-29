def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Grammar:
        expr -> term (('+' | '%') term)*
        term -> factor (('*' | '$') factor)*
        factor -> ['~'] primary
        primary -> NUMBER | '(' expr ')'
    
    Operator precedence (highest to lowest):
        * (level 3, left assoc)
        % (level 2, left assoc)
        + (level 2, left assoc)
        $ (level 1, left assoc)
    
    Note: % and + are at the same level but different operators.
    Since they share the same level and are left-associative, we need to handle them carefully.
    
    Actually, looking at the table more carefully:
    - * is level 3
    - % and + are level 2
    - $ is level 1
    
    For operators at the same level with left associativity, we process them left to right.
    """
    if expr is None:
        raise ValueError("Empty expression")
    
    s = expr.strip()
    if not s:
        raise ValueError("Empty expression")
    
    pos = 0
    
    def peek():
        nonlocal pos
        if pos < len(s):
            return s[pos]
        return None
    
    def advance():
        nonlocal pos
        ch = s[pos]
        pos += 1
        return ch
    
    def skip_whitespace():
        nonlocal pos
        while pos < len(s) and s[pos] == ' ':
            pos += 1
    
    def parse_expr():
        """Parse addition/subtraction level (level 1 and 2 operators)."""
        left = parse_term()
        
        while True:
            skip_whitespace()
            ch = peek()
            if ch == '+':
                advance()
                right = parse_term()
                # + : a divided by b, rounded towards negative infinity
                left = math.floor_div(left, right)
            elif ch == '%':
                advance()
                right = parse_term()
                # % : a divided by b, rounded towards zero
                left = trunc_div(left, right)
            else:
                break
        
        return left
    
    def parse_term():
        """Parse multiplication/remainder level (level 3 and level 1 operators)."""
        left = parse_factor()
        
        while True:
            skip_whitespace()
            ch = peek()
            if ch == '*':
                advance()
                right = parse_factor()
                # * : remainder of a / b with sign of a
                left = trunc_remainder(left, right)
            elif ch == '$':
                advance()
                right = parse_factor()
                # $ : a - b
                left = left - right
            else:
                break
        
        return left
    
    def parse_factor():
        """Parse unary negation and primary expressions."""
        skip_whitespace()
        neg_count = 0
        while peek() == '~':
            advance()
            neg_count += 1
        
        val = parse_primary()
        
        # Apply negation: ~ is prefix negation
        # ~x = -x, so ~~x = x
        if neg_count % 2 == 1:
            val = -val
        
        return val
    
    def parse_primary():
        """Parse a number or parenthesized expression."""
        skip_whitespace()
        ch = peek()
        
        if ch is None:
            raise ValueError("Missing operand")
        
        if ch == '(':
            advance()  # consume '('
            val = parse_expr()
            skip_whitespace()
            if peek() != ')':
                raise ValueError("Unbalanced parentheses")
            advance()  # consume ')'
            return val
        elif ch.isdigit():
            return parse_number()
        else:
            raise ValueError(f"Unknown character: {ch}")
    
    def parse_number():
        """Parse a non-negative decimal integer."""
        skip_whitespace()
        start = pos
        while pos < len(s) and s[pos].isdigit():
            pos += 1
        if pos == start:
            raise ValueError("Missing operand")
        num_str = s[start:pos]
        return int(num_str)
    
    import math
    
    def trunc_div(a, b):
        """a divided by b, rounded towards zero."""
        if b == 0:
            raise ZeroDivisionError("Division by zero")
        # Python's // rounds towards negative infinity
        # We want truncation towards zero
        result = int(a / b)
        return result
    
    def trunc_remainder(a, b):
        """Remainder of a / b with the sign of a."""
        if b == 0:
            raise ZeroDivisionError("Division by zero")
        # a - b * trunc(a / b)
        return a - b * trunc_div(a, b)
    
    def floor_div(a, b):
        """a divided by b, rounded towards negative infinity."""
        if b == 0:
            raise ZeroDivisionError("Division by zero")
        return math.floor(a / b)
    
    result = parse_expr()
    skip_whitespace()
    if pos < len(s):
        raise ValueError(f"Leftover token at position {pos}: {s[pos:]}")
    
    return result
