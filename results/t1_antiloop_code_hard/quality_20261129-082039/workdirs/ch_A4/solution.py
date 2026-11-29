import math

def evaluate(expr: str) -> int:
    # Tokenizer state
    pos = 0
    s = expr
    
    def peek():
        nonlocal pos
        while pos < len(s) and s[pos].isspace():
            pos += 1
        if pos < len(s):
            return s[pos]
        return None

    def consume(expected=None):
        nonlocal pos
        while pos < len(s) and s[pos].isspace():
            pos += 1
        if pos >= len(s):
            if expected is not None:
                raise ValueError(f"Expected '{expected}' but reached end of string")
            return None
        char = s[pos]
        if expected is not None and char != expected:
            raise ValueError(f"Expected '{expected}' but got '{char}'")
        pos += 1
        return char

    def parse_number():
        nonlocal pos
        start = pos
        while pos < len(s) and s[pos].isdigit():
            pos += 1
        if pos == start:
            raise ValueError("Expected a number")
        return int(s[start:pos])

    def parse_factor():
        nonlocal pos
        char = peek()
        if char is None:
            raise ValueError("Unexpected end of expression")
        
        if char == '!':
            consume('!')
            val = parse_factor()
            return -val
        elif char == '(':
            consume('(')
            val = parse_expression()
            consume(')')
            return val
        elif char.isdigit():
            return parse_number()
        else:
            raise ValueError(f"Unexpected character '{char}'")

    def parse_term():
        nonlocal pos
        left = parse_factor()
        while True:
            char = peek()
            if char in ('#', '*', '&'):
                op = consume()
                right = parse_factor()
                if op == '#':
                    if right == 0:
                        raise ZeroDivisionError("Division by zero")
                    left = left - right * math.floor(left / right)
                elif op == '*':
                    if right == 0:
                        raise ZeroDivisionError("Division by zero")
                    left = left - right * int(left / right)
                elif op == '&':
                    left = left + right
            else:
                break
        return left

    def parse_expression():
        nonlocal pos
        left = parse_term()
        char = peek()
        if char == '@':
            consume('@')
            right = parse_expression() # Right associative
            left = abs(left - right)
        return left

    # Initial check for empty string
    if not expr or not expr.strip():
        raise ValueError("Empty expression")

    result = parse_expression()
    
    # Check for leftover tokens
    while pos < len(s) and s[pos].isspace():
        pos += 1
    if pos < len(s):
        raise ValueError("Leftover tokens")
        
    return result
