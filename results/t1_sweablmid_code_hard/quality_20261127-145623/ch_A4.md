```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    """
    # Tokenizer
    tokens = []
    i = 0
    s = expr.strip()
    if not s:
        raise ValueError("Empty expression")
    
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit():
            j = i
            while j < len(s) and s[j].isdigit():
                j += 1
            tokens.append(('NUM', int(s[i:j])))
            i = j
        elif c == '!':
            tokens.append(('NOT', '!'))
            i += 1
        elif c == '(':
            tokens.append(('LPAREN', '('))
            i += 1
        elif c == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
        elif c == '#':
            tokens.append(('HASH', '#'))
            i += 1
        elif c == '*':
            tokens.append(('STAR', '*'))
            i += 1
        elif c == '&':
            tokens.append(('AMP', '&'))
            i += 1
        elif c == '@':
            tokens.append(('AT', '@'))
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
        result = parse_at()
        return result
    
    def parse_at():
        """Parse @ operator (level 2, right associative)."""
        left = parse_hash_star_amp()
        while peek() and peek()[0] == 'AT':
            consume()  # consume @
            right = parse_at()  # right associative
            left = abs(left - right)
        return left
    
    def parse_hash_star_amp():
        """Parse #, *, & (level 3, left associative)."""
        left = parse_not()
        while peek() and peek()[0] in ('HASH', 'STAR', 'AMP'):
            op = consume()
            right = parse_not()
            if op[0] == 'HASH':
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # a # b = remainder of a/b with sign of b
                # a - b * floor(a / b)
                left = left - right * (left // right)
            elif op[0] == 'STAR':
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # a * b = remainder of a/b with sign of a
                # a - b * trunc(a / b)
                # trunc is int(a/b) towards zero
                if left >= 0 and right > 0:
                    q = left // right
                elif left >= 0 and right < 0:
                    q = -((-left) // right)
                elif left < 0 and right > 0:
                    q = -(((-left)) // right)
                else:
                    q = (-left) // (-right)
                # Actually, let's use math.trunc
                import math
                q = math.trunc(left / right)
                left = left - right * q
            elif op[0] == 'AMP':
                left = left + right
        return left
    
    def parse_not():
        """Parse ! prefix negation."""
        if peek() and peek()[0] == 'NOT':
            consume()  # consume !
            val = parse_not()  # !!3 -> !(!3)
            return -val
        return parse_primary()
    
    def parse_primary():
        """Parse primary: number or parenthesized expression."""
        tok = peek()
        if tok is None:
            raise ValueError("Missing operand")
        if tok[0] == 'NUM':
            consume()
            return tok[1]
        if tok[0] == 'LPAREN':
            consume()  # consume (
            result = parse_expr()
            if peek() is None or peek()[0] != 'RPAREN':
                raise ValueError("Unbalanced parentheses")
            consume()  # consume )
            return result
        raise ValueError(f"Unexpected token: {tok}")
    
    result = parse_expr()
    
    # Check for leftover tokens
    if pos < len(tokens):
        raise ValueError(f"Leftover token: {tokens[pos]}")
    
    return result
```