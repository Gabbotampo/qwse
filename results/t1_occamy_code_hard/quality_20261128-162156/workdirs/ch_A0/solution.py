def evaluate(expr: str) -> int:
    """Evaluate a small integer expression language."""
    # We'll write a recursive descent parser / Pratt parser.
    # Grammar:
    # expr     -> add_expr
    # add_expr -> mul_expr (('+' | '@' | '-') add_expr)?   # these are level 3, right associative
    # Wait, the problem says level 3 operators: -, @, + all level 3 right associative.
    # And $ is level 1 left associative.
    # Higher level binds tighter. So level 3 is higher precedence than level 1.
    # So $ has lowest precedence.
    # Let me re-read: "a higher level binds tighter; operators of the same level share its associativity"
    # level 3 > level 1. So $ (level 1) is lowest precedence.
    #
    # So precedence (higher = binds tighter):
    # level 3: -, @, + (right associative)
    # level 1: $ (left associative)
    #
    # Unary ~ binds tighter than every binary operator.
    #
    # Let me define the grammar with precedence:
    # expr     -> dollar_expr
    # dollar_expr -> plus_expr ('$' dollar_expr)?   # left associative, level 1
    # plus_expr  -> neg_expr ( ('+' | '@' | '-') plus_expr )?  # right associative, level 3
    # neg_expr   -> '~' neg_expr | primary
    # primary    -> '(' expr ')' | number
    #
    # Wait, need to be careful. The level 3 operators are right associative.
    # a + b + c -> a + (b + c)
    # a - b - c -> a - (b - c)
    # a @ b @ c -> a @ (b @ c)
    #
    # And $ is left associative:
    # a $ b $ c -> (a $ b) $ c
    #
    # Let me implement with a tokenizer and recursive descent.

    s = expr.strip()
    if not s:
        raise ValueError("empty expression")

    # Tokenizer
    tokens = []
    i = 0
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
            continue
        if c == '~':
            tokens.append(('UNARY_NOT', '~'))  # prefix negation
            i += 1
            continue
        if c == '(':
            tokens.append(('LPAREN', '('))
            i += 1
            continue
        if c == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
            continue
        if c == '-':
            tokens.append(('MINUS', '-'))
            i += 1
            continue
        if c == '+':
            tokens.append(('PLUS', '+'))
            i += 1
            continue
        if c == '@':
            tokens.append(('AT', '@'))
            i += 1
            continue
        if c == '$':
            tokens.append(('DOLLAR', '$'))
            i += 1
            continue
        raise ValueError(f"unknown character: {c!r}")

    # Now parse with an index pointer
    pos = [0]  # mutable index

    def peek():
        if pos[0] < len(tokens):
            return tokens[pos[0]]
        return None

    def consume(expected_type=None):
        tok = peek()
        if tok is None:
            if expected_type is None:
                raise ValueError("missing operand or unexpected end")
            raise ValueError(f"expected {expected_type}, got end of input")
        if expected_type is not None and tok[0] != expected_type:
            raise ValueError(f"expected {expected_type}, got {tok[0]}")
        pos[0] += 1
        return tok

    def parse_expr():
        return parse_dollar()

    def parse_dollar():
        left = parse_plus()
        while peek() and peek()[0] == 'DOLLAR':
            consume('DOLLAR')
            right = parse_dollar()  # left associative: a $ b $ c = (a $ b) $ c... 
            # Wait, left associative means we group left. 
            # a $ b $ c -> (a $ b) $ c
            # So after consuming the first $, we parse the rest as a dollar_expr which would be right-recursive.
            # Hmm, let me think. For left associative, the standard way:
            # dollar_expr -> dollar_expr '$' plus_expr  (left recursive)
            # But recursive descent prefers right recursion. To get left associativity with right recursion, we loop.
            # Actually, let me reconsider. Let me use the iterative approach for left associative operators.
            left = op_dollar(left, right)
        return left

    def parse_plus():
        left = parse_neg()
        # level 3, right associative. So a + b + c = a + (b + c).
        # This is right recursion: plus_expr -> neg_expr ('+' plus_expr)?
        tok = peek()
        if tok and tok[0] in ('PLUS', 'AT', 'MINUS'):
            op = consume()
            right = parse_plus()  # right associative: recurse into parse_plus
            left = apply_op(op[0], left, right)
        return left

    def parse_neg():
        if peek() and peek()[0] == 'UNARY_NOT':
            consume('UNARY_NOT')
            operand = parse_neg()  # ~~3 -> ~(~3), binds tighter
            return op_neg(operand)
        return parse_primary()

    def parse_primary():
        tok = peek()
        if tok is None:
            raise ValueError("missing operand")
        if tok[0] == 'NUM':
            consume('NUM')
            return tok[1]
        if tok[0] == 'LPAREN':
            consume('LPAREN')
            val = parse_expr()
            rparen = peek()
            if rparen is None or rparen[0] != 'RPAREN':
                raise ValueError("unbalanced parentheses: missing ')'")
            consume('RPAREN')
            return val
        if tok[0] in ('PLUS', 'AT', 'MINUS', 'DOLLAR', 'RPAREN'):
            # unexpected binary operator or closing paren
            raise ValueError(f"missing operand, found {tok[0]}")
        raise ValueError(f"unexpected token: {tok[0]}")

    result = parse_expr()

    # Check for leftover tokens
    if pos[0] < len(tokens):
        raise ValueError("leftover token")

    return result


def op_neg(operand: int) -> int:
    """Prefix negation ~a = -a."""
    return -operand


def op_dollar(a: int, b: int) -> int:
    """a $ b = a - b."""
    return a - b


def apply_op(op: str, a: int, b: int) -> int:
    """Apply a level-3 binary operator."""
    if op == '+':
        # remainder of a / b with sign of b: a - b * floor(a / b)
        if b == 0:
            raise ZeroDivisionError("division by zero")
        # Python's // is floor division
        return a - b * (a // b)
    elif op == '@':
        return a + b
    elif op == '-':
        return max(a, b)
    else:
        raise ValueError(f"unknown operator: {op}")
