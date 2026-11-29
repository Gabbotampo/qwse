```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    """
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
        elif c == '~':
            tokens.append(('UNARY_MINUS', '~'))
            i += 1
        elif c == '(':
            tokens.append(('LPAREN', '('))
            i += 1
        elif c == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
        elif c == '-':
            tokens.append(('MINUS', '-'))
            i += 1
        elif c == '@':
            tokens.append(('AT', '@'))
            i += 1
        elif c == '+':
            tokens.append(('PLUS', '+'))
            i += 1
        elif c == '$':
            tokens.append(('DOLLAR', '$'))
            i += 1
        else:
            raise ValueError(f"Unknown character: {c}")
    
    if not tokens:
        raise ValueError("Empty expression")
    
    # Parser
    pos = 0
    
    def peek():
        nonlocal pos
        if pos < len(tokens):
            return tokens[pos]
        return None
    
    def consume():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok
    
    def expect_type(ttype):
        tok = peek()
        if tok is None or tok[0] != ttype:
            raise ValueError(f"Expected {ttype}, got {tok}")
        return consume()
    
    def parse_expr():
        """Parse the entire expression."""
        result = parse_level3()
        if pos < len(tokens):
            raise ValueError("Leftover token")
        return result
    
    def parse_level3():
        """Parse level 3 operators: -, @, + (right associative)."""
        left = parse_level1()
        while peek() is not None and peek()[0] in ('MINUS', 'AT', 'PLUS'):
            op = consume()
            right = parse_level3()  # right associative
            if op[0] == 'MINUS':
                left = max(left, right)
            elif op[0] == 'AT':
                left = left + right
            elif op[0] == 'PLUS':
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # remainder of a / b with the sign of b
                # a - b * floor(a / b)
                left = left - right * (left // right)
        return left
    
    def parse_level1():
        """Parse level 1 operators: $ (left associative)."""
        left = parse_unary()
        while peek() is not None and peek()[0] == 'DOLLAR':
            consume()
            right = parse_unary()
            left = left - right
        return left
    
    def parse_unary():
        """Parse unary ~ and parentheses."""
        if peek() is None:
            raise ValueError("Missing operand")
        
        if peek()[0] == 'UNARY_MINUS':
            consume()
            val = parse_unary()
            return -val
        
        if peek()[0] == 'LPAREN':
            consume()
            val = parse_level3()
            if peek() is None or peek()[0] != 'RPAREN':
                raise ValueError("Unbalanced parentheses")
            consume()
            return val
        
        if peek()[0] == 'NUM':
            return consume()[1]
        
        raise ValueError("Unexpected token")
    
    return parse_expr()
```