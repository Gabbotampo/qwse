```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Grammar (from lowest to highest precedence):
    expr -> term (('+' | '/' | '%' | '#') term)*
    But actually, let's define levels properly:
    
    Level 1: + (left associative)
    Level 2: / (right associative)
    Level 3: % and # (right associative)
    
    Wait, let me re-read the table:
    % : |a - b|, level 3, right
    # : a divided by b, rounded towards zero, level 3, right
    / : remainder of a / b with sign of a, level 2, right
    + : remainder of a / b with sign of b, level 1, left
    
    So precedence (higher binds tighter):
    Level 3 (% and #) > Level 2 (/) > Level 1 (+)
    
    Let me think about this more carefully with a recursive descent parser.
    
    expr -> add_expr
    add_expr -> mul_expr (('+' | '/') mul_expr)*  -- wait, + is level 1, / is level 2
    
    Actually, let's think of it as:
    - + has lowest precedence (level 1), left associative
    - / has medium precedence (level 2), right associative  
    - % and # have highest precedence (level 3), right associative
    
    So the grammar:
    expr -> term (('+' term)* )  -- but / is higher than +, so we need to handle that
    
    Let me define:
    expr -> add_expr
    add_expr -> mul_expr (('+' mul_expr)* )  -- + is left associative, level 1
    
    Wait, but / is level 2 which is higher than +. So in "a + b / c", / binds tighter, so it's "a + (b / c)".
    
    Let me define levels properly:
    Level 1: + (left associative)
    Level 2: / (right associative)
    Level 3: % and # (right associative)
    
    Grammar:
    expr -> add_expr
    add_expr -> mul_expr (('+' mul_expr)* )  -- left associative +
    
    mul_expr -> unary_expr (('/' | '%' | '#') unary_expr)*  -- right associative for /, %, #
    
    Wait, but / is level 2 and %/# are level 3. So %/# bind tighter than /.
    
    Let me reconsider. If % and # are level 3 and / is level 2, then in "a / b % c", % binds tighter: "a / (b % c)".
    
    So:
    expr -> add_expr
    add_expr -> mul_expr (('+' mul_expr)* )  -- left associative +
    
    mul_expr -> div_expr (('/' div_expr)* )  -- right associative /
    
    div_expr -> unary_expr (('%' | '#') unary_expr)*  -- right associative % and #
    
    unary_expr -> ('!' unary_expr) | primary
    
    primary -> '(' expr ')' | number
    
    Let me verify with examples:
    - "!!3" -> !(!3) -> 3. Correct.
    - "a + b / c" -> a + (b / c) since / is level 2 > + level 1. Correct.
    - "a / b % c" -> a / (b % c) since % is level 3 > / level 2. Correct.
    - "a % b # c" -> a % (b # c) since both are level 3 and right associative. Correct.
    
    Now let's implement this.
    """
    
    class Parser:
        def __init__(self, s: str):
            self.s = s
            self.pos = 0
            self.n = len(s)
        
        def peek(self):
            if self.pos < self.n:
                return self.s[self.pos]
            return None
        
        def advance(self):
            ch = self.s[self.pos]
            self.pos += 1
            return ch
        
        def skip_whitespace(self):
            while self.pos < self.n and self.s[self.pos] in ' \t\n\r':
                self.pos += 1
        
        def parse(self):
            self.skip_whitespace()
            if self.pos >= self.n:
                raise ValueError("Empty expression")
            result = self.parse_add_expr()
            self.skip_whitespace()
            if self.pos < self.n:
                raise ValueError(f"Leftover token: {self.s[self.pos]}")
            return result
        
        def parse_add_expr(self):
            """Parse addition (level 1, left associative)"""
            left = self.parse_mul_expr()
            while self.peek() == '+':
                self.advance()  # consume '+'
                right = self.parse_mul_expr()
                # + is remainder of a / b with sign of b: a - b * floor(a / b)
                left = self.add_op(left, right)
            return left
        
        def add_op(self, a, b):
            """a + b = a - b * floor(a / b)"""
            if b == 0:
                raise ZeroDivisionError("Division by zero")
            # floor division
            # Python's // is floor division
            return a - b * (a // b)
        
        def parse_mul_expr(self):
            """Parse multiplication-like operators: / (level 2, right associative)"""
            left = self.parse_div_expr()
            while self.peek() == '/':
                self.advance()  # consume '/'
                right = self.parse_div_expr()
                # / is remainder of a / b with sign of a: a - b * trunc(a / b)
                left = self.div_op(left, right)
            return left
        
        def div_op(self, a, b):
            """a / b = a - b * trunc(a / b)"""
            if b == 0:
                raise ZeroDivisionError("Division by zero")
            # truncation towards zero
            if a >= 0 and b >= 0:
                trunc = a // b
            elif a >= 0 and b < 0:
                trunc = -((-a) // b)
            elif a < 0 and b >= 0:
                trunc = -(((-a)) // b)
            else:
                trunc = (-a) // (-b)
            # More robust: use math.trunc equivalent
            # trunc(a/b) towards zero
            import math
            trunc_val = math.trunc(a / b)
            return a - b * trunc_val
        
        def parse_div_expr(self):
            """Parse % and # (level 3, right associative)"""
            left = self.parse_unary_expr()
            while self.peek() in ('%', '#'):
                op = self.advance()
                right = self.parse_div_expr()  # right associative
                if op == '%':
                    left = abs(left - right)
                elif op == '#':
                    # a divided by b, rounded towards zero
                    if right == 0:
                        raise ZeroDivisionError("Division by zero")
                    import math
                    left = math.trunc(left / right)
            return left
        
        def parse_unary_expr(self):
            """Parse prefix ! operators"""
            if self.peek() == '!':
                self.advance()
                operand = self.parse_unary_expr()
                return -operand
            return self.parse_primary()
        
        def parse_primary(self):
            """Parse primary: parentheses or number"""
            self.skip_whitespace()
            ch = self.peek()
            if ch == '(':
                self.advance()  # consume '('
                result = self.parse_add_expr()
                self.skip_whitespace()
                if self.peek() != ')':
                    raise ValueError("Unbalanced parentheses")
                self.advance()  # consume ')'
                return result
            elif ch is not None and ch.isdigit():
                return self.parse_number()
            elif ch == '!':
                # Unary ! on a primary
                return self.parse_unary_expr()
            else:
                raise ValueError(f"Unexpected character: {ch}")
        
        def parse_number(self):
            """Parse a non-negative integer"""
            start = self.pos
            while self.pos < self.n and self.s[self.pos].isdigit():
                self.pos += 1
            if start == self.pos:
                raise ValueError("Missing operand")
            num_str = self.s[start:self.pos]
            return int(num_str)
    
    parser = Parser(expr)
    return parser.parse()
```