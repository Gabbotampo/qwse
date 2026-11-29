def evaluate(expr: str) -> int:
    tokens = tokenize(expr)
    pos = [0]
    
    def current():
        if pos[0] < len(tokens):
            return tokens[pos[0]]
        return None
    
    def consume():
        t = tokens[pos[0]]
        pos[0] += 1
        return t
    
    def parse_expr():
        return parse_add()
    
    def parse_add():
        left = parse_div()
        while current() == '+':
            consume()
            right = parse_div()
            left = left - right * (left // right if (left ^ right) >= 0 or left % right == 0 else (left // right) - 1)
            # Actually, let me use the formula: a + b = a - b * floor(a/b)
            # floor(a/b) in Python is just a // b
            left = left - right * (left // right)
        return left
    
    def parse_div():
        left = parse_mod()
        if current() == '/':
            consume()
            right = parse_mod()
            # a / b = a - b * trunc(a/b)
            trunc = int(left / right)
            return left - right * trunc
        return left
    
    def parse_mod():
        left = parse_hash()
        if current() == '%':
            consume()
            right = parse_hash()
            return abs(left - right)
        return left
    
    def parse_hash():
        left = parse_neg()
        if current() == '#':
            consume()
            right = parse_neg()
            if right == 0:
                raise ZeroDivisionError("division by zero")
            return int(left / right)
        return left
    
    def parse_neg():
        if current() == '!':
            consume()
            operand = parse_neg()
            return -operand
        return parse_primary()
    
    def parse_primary():
        t = current()
        if t is None:
            raise ValueError("missing operand")
        if t == '(':
            consume()
            result = parse_expr()
            if current() != ')':
                raise ValueError("unbalanced parentheses")
            consume()
            return result
        if isinstance(t, int):
            consume()
            return t
        raise ValueError(f"unknown character: {t}")
    
    result = parse_expr()
    if pos[0] < len(tokens):
        raise ValueError("leftover token")
    return result


def tokenize(expr: str):
    if not expr or not expr.strip():
        raise ValueError("empty string")
    
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in '0123456789':
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        elif c in '!()#+/%':
            tokens.append(c)
            i += 1
        else:
            raise ValueError(f"unknown character: {c}")
    return tokens
