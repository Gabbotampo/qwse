def evaluate(expr: str) -> int:
    # tokenize and parse
    pos = 0
    s = expr
    
    def peek():
        nonlocal pos
        if pos < len(s):
            return s[pos]
        return None
    
    def consume(expected=None):
        nonlocal pos
        ch = s[pos]
        if expected is not None and ch != expected:
            raise ValueError(f"Expected {expected} but found {ch}")
        pos += 1
        return ch
    
    def skip_whitespace():
        nonlocal pos
        while pos < len(s) and s[pos] == ' ':
            pos += 1
    
    def parse_expr():  # level 1: $, right associative
        left = parse_add()
        while peek() == '$':
            consume('$')
            right = parse_expr()  # right associative
            left = abs(left - right)
        return left
    
    def parse_add():  # level 2: /, - right associative
        left = parse_mul()
        while peek() in ('/', '-'):
            op = consume()
            right = parse_add()  # right associative
            if op == '/':
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                left = left // right
            else:  # '-'
                left = left + right
        return left
    
    def parse_mul():  # level 3: +, left associative
        left = parse_unary()
        while peek() == '+':
            consume('+')
            right = parse_unary()
            left = max(left, right)
        return left
    
    def parse_unary():
        if peek() == '~':
            consume('~')
            operand = parse_unary()
            return -operand
        return parse_primary()
    
    def parse_primary():
        skip_whitespace()
        ch = peek()
        if ch is None:
            raise ValueError("Unexpected end of expression")
        if ch.isdigit():
            start = pos
            while pos < len(s) and s[pos].isdigit():
                pos += 1
            return int(s[start:pos])
        elif ch == '(':
            consume('(')
            skip_whitespace()
            val = parse_expr()
            skip_whitespace()
            if peek() != ')':
                raise ValueError("Unbalanced parentheses")
            consume(')')
            return val
        else:
            raise ValueError(f"Unknown character: {ch}")
    
    skip_whitespace()
    if peek() is None:
        raise ValueError("Empty expression")
    result = parse_expr()
    skip_whitespace()
    if peek() is not None:
        raise ValueError("Leftover token")
    return result
