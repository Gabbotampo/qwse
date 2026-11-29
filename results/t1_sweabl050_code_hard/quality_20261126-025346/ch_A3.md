```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    """
    # Tokenizer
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
        elif c == '!':
            tokens.append(('NOT', '!'))
            i += 1
        elif c == '(':
            tokens.append(('LPAREN', '('))
            i += 1
        elif c == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
        elif c == '%':
            tokens.append(('MOD', '%'))
            i += 1
        elif c == '#':
            tokens.append(('DIV', '#'))
            i += 1
        elif c == '/':
            tokens.append(('REM', '/'))
            i += 1
        elif c == '+':
            tokens.append(('ADD', '+'))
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
        """
        Parse the expression using recursive descent.
        Grammar:
        expr -> add_expr
        add_expr -> rem_expr (('+' rem_expr)*)
        rem_expr -> div_expr (('/' div_expr)*)
        div_expr -> mod_expr (('#' mod_expr)*)
        mod_expr -> not_expr (('%' not_expr)*  -- right associative)
        not_expr -> '!' not_expr | primary
        primary -> NUM | '(' expr ')'
        """
        return parse_add()
    
    def parse_add():
        left = parse_rem()
        while peek() and peek()[0] == 'ADD':
            consume()  # consume '+'
            right = parse_rem()
            left = add_op(left, right)
        return left
    
    def parse_rem():
        left = parse_div()
        while peek() and peek()[0] == 'REM':
            consume()  # consume '/'
            right = parse_div()
            left = rem_op(left, right)
        return left
    
    def parse_div():
        left = parse_mod()
        while peek() and peek()[0] == 'DIV':
            consume()  # consume '#'
            right = parse_mod()
            left = div_op(left, right)
        return left
    
    def parse_mod():
        left = parse_not()
        # Right associative: parse right side first
        while peek() and peek()[0] == 'MOD':
            consume()  # consume '%'
            right = parse_not()
            left = mod_op(left, right)
        return left
    
    def parse_not():
        if peek() and peek()[0] == 'NOT':
            consume()  # consume '!'
            operand = parse_not()
            return -operand
        return parse_primary()
    
    def parse_primary():
        tok = peek()
        if tok is None:
            raise ValueError("Missing operand")
        if tok[0] == 'NUM':
            consume()
            return tok[1]
        if tok[0] == 'LPAREN':
            consume()  # consume '('
            result = parse_expr()
            if peek() is None or peek()[0] != 'RPAREN':
                raise ValueError("Unbalanced parentheses")
            consume()  # consume ')'
            return result
        raise ValueError(f"Unexpected token: {tok}")
    
    def add_op(a, b):
        """a + b: remainder of a/b with sign of b: a - b * floor(a/b)"""
        if b == 0:
            raise ZeroDivisionError("Division by zero")
        # floor division: math.floor(a / b)
        # In Python, // is floor division
        return a - b * (a // b)
    
    def rem_op(a, b):
        """a / b: remainder of a/b with sign of a: a - b * trunc(a/b)"""
        if b == 0:
            raise ZeroDivisionError("Division by zero")
        # trunc(a/b) is int(a/b) in Python for integers
        return a - b * int(a / b)
    
    def div_op(a, b):
        """a # b: a divided by b, rounded towards zero"""
        if b == 0:
            raise ZeroDivisionError("Division by zero")
        return int(a / b)
    
    def mod_op(a, b):
        """a % b: |a - b|"""
        return abs(a - b)
    
    result = parse_expr()
    
    # Check for leftover tokens
    if pos < len(tokens):
        raise ValueError("Leftover tokens")
    
    return result
```