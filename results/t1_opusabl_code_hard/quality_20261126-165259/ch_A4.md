```python
def evaluate(expr: str) -> int:
    """Evaluate a small integer expression language."""
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
    
    pos = [0]  # mutable index
    
    def peek():
        if pos[0] < len(tokens):
            return tokens[pos[0]]
        return None
    
    def consume():
        t = tokens[pos[0]]
        pos[0] += 1
        return t
    
    def expect(op):
        t = consume()
        if t != op:
            raise ValueError(f"Expected '{op}', got '{t}'")
        return t
    
    def parse_at():
        """Parse @ (right-associative, level 2)."""
        left = parse_hash()
        while peek() == '@':
            consume()
            right = parse_at()  # right-associative
            left = abs(left - right)
        return left
    
    def parse_hash():
        """Parse # and * (left-associative, level 3)."""
        left = parse_and()
        while peek() in ('#', '*'):
            op = consume()
            right = parse_and()
            if op == '#':
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = left - right * (left // right)
            else:  # '*'
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = left - right * (int(left / right))
        return left
    
    def parse_and():
        """Parse & (left-associative, level 3)."""
        left = parse_not()
        while peek() == '&':
            consume()
            right = parse_not()
            left = left + right
        return left
    
    def parse_not():
        """Parse ! prefix negation."""
        if peek() == '!':
            consume()
            return -parse_not()
        return parse_primary()
    
    def parse_primary():
        """Parse a primary: number or parenthesized expression."""
        t = peek()
        if t is None:
            raise ValueError("Missing operand")
        if t == '(':
            consume()
            val = parse_at()
            expect(')')
            return val
        if isinstance(t, int):
            consume()
            return t
        raise ValueError(f"Unexpected token: {t}")
    
    result = parse_at()
    if pos[0] < len(tokens):
        raise ValueError(f"Leftover token: {tokens[pos[0]]}")
    return result


def _tokenize(expr: str):
    """Tokenize the expression string."""
    tokens = []
    i = 0
    n = len(expr)
    
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c == '(':
            tokens.append('(')
            i += 1
        elif c == ')':
            tokens.append(')')
            i += 1
        elif c == '!':
            tokens.append('!')
            i += 1
        elif c == '#':
            tokens.append('#')
            i += 1
        elif c == '*':
            tokens.append('*')
            i += 1
        elif c == '&':
            tokens.append('&')
            i += 1
        elif c == '@':
            tokens.append('@')
            i += 1
        elif c.isdigit():
            j = i
            while j < n and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        else:
            raise ValueError(f"Unknown character: '{c}'")
    
    return tokens
```