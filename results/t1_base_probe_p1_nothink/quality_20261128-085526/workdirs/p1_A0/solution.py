def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Grammar:
        expr -> term (('+' | '^' | '#' | '%') term)*
        term -> factor ('^' factor)*   # right associative
        factor -> ['!'] primary
        primary -> NUMBER | '(' expr ')'
    
    Operator precedence (higher binds tighter):
    Level 3: ^, #, % (right associative)
    Level 1: + (right associative)
    
    Wait, let me re-read the table:
    ^, #, % are level 3, right associative
    + is level 1, right associative
    
    So ^, #, % bind tighter than +.
    """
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
    
    def parse_number():
        """Parse a non-negative integer."""
        nonlocal pos
        if pos >= len(s) or not s[pos].isdigit():
            raise ValueError(f"Expected digit at position {pos}")
        start = pos
        while pos < len(s) and s[pos].isdigit():
            pos += 1
        return int(s[start:pos])
    
    def parse_primary():
        """Parse a primary: !* (expr) or number."""
        nonlocal pos
        skip_whitespace()
        
        # Handle prefix negation
        neg_count = 0
        while pos < len(s) and s[pos] == '!':
            neg_count += 1
            pos += 1
        
        skip_whitespace()
        
        if pos >= len(s):
            raise ValueError("Missing operand after negation")
        
        if s[pos] == '(':
            pos += 1  # consume '('
            result = parse_expr()
            skip_whitespace()
            if pos >= len(s) or s[pos] != ')':
                raise ValueError("Unbalanced parentheses")
            pos += 1  # consume ')'
        elif s[pos].isdigit():
            result = parse_number()
        else:
            raise ValueError(f"Unexpected character: {s[pos]}")
        
        # Apply negation: ! is prefix negation. !!3 = 3, so ! is identity? 
        # Wait: "! is a prefix negation that binds tighter than every binary operator (!!3 is 3)."
        # So !x means negate x? But !!3 = 3 means double negation is identity.
        # So ! is standard negation: !3 = -3, !!3 = 3.
        # But operands are non-negative. The result can be negative.
        for _ in range(neg_count):
            result = -result
        
        return result
    
    def parse_factor():
        """Parse factors with ^, #, % operators (level 3, right associative)."""
        nonlocal pos
        left = parse_primary()
        
        skip_whitespace()
        while pos < len(s) and s[pos] in ('^', '#', '%'):
            op = advance()
            skip_whitespace()
            right = parse_primary()
            
            if op == '^':
                # a ^ b = a - b
                left = left - right
            elif op == '#':
                # a # b = max(a, b)
                left = max(left, right)
            elif op == '%':
                # a % b = smaller of a and b
                left = min(left, right)
            
            skip_whitespace()
        
        return left
    
    def parse_expr():
        """Parse expression with + operator (level 1, right associative)."""
        nonlocal pos
        left = parse_factor()
        
        skip_whitespace()
        while pos < len(s) and s[pos] == '+':
            advance()  # consume '+'
            skip_whitespace()
            right = parse_factor()
            
            # a + b = remainder of a / b with sign of b
            # a - b * floor(a / b)
            if right == 0:
                raise ZeroDivisionError("Division by zero")
            
            # Python's math.floor division
            import math
            left = left - right * math.floor(left / right)
            
            skip_whitespace()
        
        return left
    
    result = parse_expr()
    skip_whitespace()
    if pos < len(s):
        raise ValueError(f"Leftover token at position {pos}: {s[pos:]}")
    
    return result
