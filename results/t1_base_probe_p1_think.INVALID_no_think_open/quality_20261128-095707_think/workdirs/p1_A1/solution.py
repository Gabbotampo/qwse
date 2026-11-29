def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Grammar:
        expr -> term (('+' | '-') term)*
        term -> factor (('*' | '#' | '&') factor)*
        factor -> ('~')* primary
        primary -> '(' expr ')' | NUMBER
    
    Operators:
        * : max(a, b), level 3, left associative
        # : abs(a - b), level 3, left associative
        & : a // b (towards zero), level 3, left associative
        + : a + b, level 2, left associative
        - : a + b (note: '-' is addition!), level 2, left associative
        ~ : prefix negation, binds tighter than all binary operators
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
        """Parse addition/subtraction (level 2). Note: '-' is addition."""
        left = parse_term()
        while True:
            skip_whitespace()
            ch = peek()
            if ch in ('+', '-'):
                advance()  # consume '+' or '-'
                right = parse_term()
                if ch == '+':
                    left = left + right
                else:  # '-' is also addition
                    left = left + right
            else:
                break
        return left
    
    def parse_term():
        """Parse multiplication, hash, and division (level 3)."""
        left = parse_factor()
        while True:
            skip_whitespace()
            ch = peek()
            if ch in ('*', '#', '&'):
                advance()  # consume operator
                right = parse_factor()
                if ch == '*':
                    left = max(left, right)
                elif ch == '#':
                    left = abs(left - right)
                elif ch == '&':
                    if right == 0:
                        raise ZeroDivisionError("Division by zero")
                    # Division towards zero
                    if (left < 0) != (right < 0):
                        left = -(-left // right) if left % right != 0 else left // right
                        # More precise: towards zero
                        left = int(left / right) if left % right != 0 else left // right
                        # Let's use a cleaner approach
                        left = left // right if (left >= 0) == (right >= 0) else -((-left) // right)
                        # Actually, let's just use int division towards zero
                        left = int(left / right)
                    else:
                        left = left // right
            else:
                break
        return left
    
    def parse_factor():
        """Parse prefix negations and primary."""
        skip_whitespace()
        neg_count = 0
        while peek() == '~':
            advance()
            neg_count += 1
        primary = parse_primary()
        # Apply negation: ~a = -a
        result = primary
        for _ in range(neg_count):
            result = -result
        return result
    
    def parse_primary():
        """Parse a number or parenthesized expression."""
        skip_whitespace()
        ch = peek()
        if ch == '(':
            advance()  # consume '('
            result = parse_expr()
            skip_whitespace()
            if peek() != ')':
                raise ValueError("Unbalanced parentheses")
            advance()  # consume ')'
            return result
        elif ch is not None and ch.isdigit():
            return parse_number()
        else:
            raise ValueError(f"Unexpected character: {ch}")
    
    def parse_number():
        """Parse a non-negative decimal integer."""
        skip_whitespace()
        start = pos
        while pos < len(s) and s[pos].isdigit():
            pos += 1
        if pos == start:
            raise ValueError("Expected a number")
        num_str = s[start:pos]
        return int(num_str)
    
    result = parse_expr()
    skip_whitespace()
    if pos < len(s):
        raise ValueError(f"Leftover token at position {pos}: {s[pos:]}")
    
    return result
