```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Grammar:
        expr     -> or_expr
        or_expr  -> xor_expr ('@' xor_expr)*
        xor_expr -> and_expr ('#' and_expr | '*' and_expr | '&' and_expr)*
        and_expr -> unary_expr
        unary_expr -> '!' unary_expr | primary
        primary  -> NUMBER | '(' expr ')'
    """
    s = expr.strip()
    if not s:
        raise ValueError("empty expression")
    
    pos = [0]  # use list for mutability in nested functions
    
    def peek():
        if pos[0] < len(s):
            return s[pos[0]]
        return None
    
    def advance():
        ch = s[pos[0]]
        pos[0] += 1
        return ch
    
    def skip_whitespace():
        while pos[0] < len(s) and s[pos[0]] == ' ':
            pos[0] += 1
    
    def parse_number():
        if pos[0] >= len(s) or not s[pos[0]].isdigit():
            raise ValueError("expected digit")
        start = pos[0]
        while pos[0] < len(s) and s[pos[0]].isdigit():
            pos[0] += 1
        return int(s[start:pos[0]])
    
    def parse_unary():
        if peek() == '!':
            advance()
            val = parse_unary()
            return -val
        return parse_primary()
    
    def parse_primary():
        ch = peek()
        if ch is None:
            raise ValueError("unexpected end of expression")
        if ch.isdigit():
            return parse_number()
        if ch == '(':
            advance()
            val = parse_or_expr()
            if peek() != ')':
                raise ValueError("unbalanced parentheses")
            advance()
            return val
        raise ValueError(f"unexpected character: {ch}")
    
    def parse_and_expr():
        left = parse_unary()
        while peek() in ('#', '*', '&'):
            op = advance()
            right = parse_unary()
            if op == '#':
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                # remainder with sign of b: a - b * floor(a / b)
                left = left - right * (left // right)
            elif op == '*':
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                # remainder with sign of a: a - b * trunc(a / b)
                # Python's % already gives sign of divisor, so we need sign of dividend
                # trunc(a/b) = int(a/b) for positive, but need care for negatives
                # Use math.trunc equivalent
                q = int(left / right) if left * right >= 0 else -int(abs(left) / abs(right))
                # Actually, let's be more careful
                # trunc(a/b): truncate toward zero
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                # Compute trunc division
                import math
                q = math.trunc(left / right)
                left = left - right * q
            elif op == '&':
                left = left + right
        return left
    
    def parse_or_expr():
        left = parse_and_expr()
        while peek() == '@':
            advance()
            right = parse_and_expr()
            left = abs(left - right)
        return left
    
    result = parse_or_expr()
    if pos[0] < len(s):
        raise ValueError("leftover tokens")
    return result
```