def evaluate(expr: str) -> int:
    """Evaluate a small integer expression language."""
    
    # Tokenizer
    def tokenize(s: str) -> list:
        tokens = []
        i = 0
        while i < len(s):
            c = s[i]
            if c.isspace():
                i += 1
                continue
            if c in '+-/*$~()':
                tokens.append(c)
                i += 1
            elif c.isdigit():
                j = i
                while j < len(s) and s[j].isdigit():
                    j += 1
                tokens.append(int(s[i:j]))
                i = j
            else:
                raise ValueError(f"Unknown character: {c}")
        return tokens
    
    tokens = tokenize(expr)
    pos = 0
    
    def peek():
        if pos < len(tokens):
            return tokens[pos]
        return None
    
    def consume():
        nonlocal pos
        t = tokens[pos]
        pos += 1
        return t
    
    def parse_expr():
        """Parse level 1: $ (absolute difference), right-associative"""
        left = parse_add()
        while peek() == '$':
            consume()
            right = parse_add()
            left = abs(left - right)
        return left
    
    def parse_add():
        """Parse level 2: / and -, right-associative"""
        left = parse_mul()
        while peek() in ('/', '-'):
            op = consume()
            right = parse_mul()
            if op == '/':
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                # Floor division towards negative infinity
                left = left // right
                # Python's // already floors towards negative infinity
            else:  # '-'
                left = left + right
        return left
    
    def parse_mul():
        """Parse level 3: + (max), left-associative"""
        left = parse_unary()
        while peek() == '+':
            consume()
            right = parse_unary()
            left = max(left, right)
        return left
    
    def parse_unary():
        """Parse prefix negation ~"""
        if peek() == '~':
            consume()
            operand = parse_unary()
            return -operand
        return parse_primary()
    
    def parse_primary():
        """Parse numbers and parenthesized expressions"""
        t = peek()
        if t is None:
            raise ValueError("Missing operand")
        if isinstance(t, int):
            consume()
            return t
        if t == '(':
            consume()
            result = parse_expr()
            if peek() != ')':
                raise ValueError("Unbalanced parentheses")
            consume()
            return result
        if t in ('+', '-', '/', '$', '~'):
            raise ValueError("Unexpected operator")
        raise ValueError("Malformed expression")
    
    if not tokens:
        raise ValueError("Empty expression")
    
    result = parse_expr()
    
    if pos != len(tokens):
        raise ValueError("Leftover tokens")
    
    return result
