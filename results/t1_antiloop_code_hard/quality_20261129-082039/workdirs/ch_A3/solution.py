import math
import re

def evaluate(expr: str) -> int:
    # Tokenize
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
        elif c in '!()#/%+':
            tokens.append(('OP', c))
            i += 1
        else:
            raise ValueError(f"Unknown character: {c}")
            
    if not tokens:
        raise ValueError("Empty expression")
        
    # Parser state
    pos = 0
    
    def peek():
        if pos < len(tokens):
            return tokens[pos]
        return None
        
    def consume():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok
        
    def parse_primary():
        nonlocal pos
        tok = peek()
        if tok is None:
            raise ValueError("Missing operand")
            
        if tok[0] == 'NUM':
            consume()
            return tok[1]
            
        if tok[0] == 'OP' and tok[1] == '(':
            consume()
            val = parse_expression(0) # Start with min prec 0
            if peek() is None or peek()[0] != 'OP' or peek()[1] != ')':
                raise ValueError("Unbalanced parentheses")
            consume() # consume ')'
            return val
            
        if tok[0] == 'OP' and tok[1] == '!':
            consume()
            val = parse_primary() # ! binds tighter, so parse next primary
            return -val
            
        raise ValueError(f"Unexpected token: {tok}")

    # Precedence map
    prec = {
        '+': 1,
        '/': 2,
        '%': 3,
        '#': 3
    }
    
    # Associativity: True for right, False for left
    assoc = {
        '+': False, # Left
        '/': True,  # Right
        '%': True,  # Right
        '#': True   # Right
    }
    
    def apply_op(op, a, b):
        if op == '%':
            return abs(a - b)
        elif op == '#':
            if b == 0:
                raise ZeroDivisionError("Division by zero")
            return int(a / b)
        elif op == '/':
            if b == 0:
                raise ZeroDivisionError("Division by zero")
            return a - b * int(a / b)
        elif op == '+':
            if b == 0:
                raise ZeroDivisionError("Division by zero")
            return a - b * math.floor(a / b)
        else:
            raise ValueError(f"Unknown operator: {op}")

    def parse_expression(min_prec):
        nonlocal pos
        lhs = parse_primary()
        
        while True:
            tok = peek()
            if tok is None or tok[0] != 'OP':
                break
                
            op_char = tok[1]
            if op_char not in prec:
                break
                
            op_prec = prec[op_char]
            if op_prec < min_prec:
                break
                
            consume() # consume operator
            
            if assoc[op_char]:
                # Right associative: recurse with same precedence
                rhs = parse_expression(op_prec)
                lhs = apply_op(op_char, lhs, rhs)
            else:
                # Left associative: recurse with higher precedence
                rhs = parse_expression(op_prec + 1)
                lhs = apply_op(op_char, lhs, rhs)
                
        return lhs

    result = parse_expression(0)
    
    if pos < len(tokens):
        raise ValueError("Leftover tokens")
        
    return result
