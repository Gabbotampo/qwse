```python
def evaluate(expr: str) -> int:
    """
    Evaluate a small integer expression language.
    
    Grammar:
        expr -> term (('+' | '/' | '%' | '#') term)*
        term -> factor ('!' | factor)*  # Actually, ! is prefix, so let's think again.
        
    Let me re-read the spec carefully.
    
    Operators and their levels:
    - % and # are level 3, right associative
    - / is level 2, right associative
    - + is level 1, left associative
    
    ! is prefix negation, binds tighter than every binary operator.
    
    Let me define the grammar properly with precedence:
    
    expr -> addition_expr
    addition_expr -> div_expr ((+ div_expr)*)  # + is level 1, left assoc
    div_expr -> mod_expr ((/ mod_expr)*)        # / is level 2, right assoc
    mod_expr -> hash_expr ((% hash_expr)*)       # % is level 3, right assoc
    hash_expr -> factor ((# factor)*)             # # is level 3, right assoc
    factor -> ('!' factor | '(' expr ')' | number)
    
    Wait, % and # are both level 3. How do they interact?
    The table says:
    % : |a - b|, level 3, right
    # : a divided by b, rounded towards zero, level 3, right
    
    Since they have the same level, and both are right associative, we need to decide how they bind.
    Typically, when operators have the same precedence and associativity, we need to know the order.
    Right associative means a % b # c is parsed as a % (b # c).
    
    But wait, % and # are different operators. Let me think about this more carefully.
    
    Actually, let me re-read: "Binary operators (a higher level binds tighter; operators of the same level share its associativity)"
    
    So % and # are both level 3, right associative. / is level 2, right associative. + is level 1, left associative.
    
    Let me define the grammar:
    
    expr -> add_expr
    add_expr -> mod_expr ((+ mod_expr)*)  # + is left associative, level 1
    mod_expr -> div_expr ((% div_expr)*)   # % is right associative, level 3
    div_expr -> hash_expr ((/ hash_expr)*) # / is right associative, level 2
    hash_expr -> factor ((# factor)*)       # # is right associative, level 3
    factor -> ('!' factor | '(' expr ')' | number)
    
    Hmm, but % and # are both level 3. If they have the same level and both are right associative, then:
    a % b # c -> a % (b # c)
    a # b % c -> a # (b % c)
    
    But what about a % b % c? Right associative: a % (b % c).
    a # b # c? Right associative: a # (b # c).
    
    What about a % b / c? / is level 2, % is level 3. Higher level binds tighter, so % binds tighter than /.
    So a % b / c -> (a % b) / c? Or a % (b / c)?
    
    Wait, "higher level binds tighter" means that % has higher precedence than /. So in a % b / c, % binds tighter, so it's (a % b) / c.
    
    Let me verify: / is level 2, % is level 3. So % has higher precedence. So a % b / c = (a % b) / c.
    
    Similarly, a / b % c: / is level 2, % is level 3. % has higher precedence, so a / (b % c).
    
    Let me redo the grammar with this understanding:
    
    expr -> add_expr
    add_expr -> div_expr ((+ div_expr)*)  # + is left associative, level 1
    div_expr -> mod_expr ((/ mod_expr)*)   # / is right associative, level 2
    mod_expr -> hash_expr ((% hash_expr)*) # % is right associative, level 3
    hash_expr -> factor ((# factor)*)       # # is right associative, level 3
    factor -> ('!' factor | '(' expr ')' | number)
    
    Wait, but % and # are both level 3. In the grammar above, mod_expr handles %, and hash_expr handles #.
    The structure is:
    - add_expr handles + (level 1, left)
    - div_expr handles / (level 2, right)
    - mod_expr handles % (level 3, right)
    - hash_expr handles # (level 3, right)
    
    But % and # are at the same level. The question is: how do they interact?
    
    In the grammar:
    mod_expr -> hash_expr ((% hash_expr)*)
    This means that % binds the result of hash_expr on the left with hash_expr on the right.
    
    hash_expr -> factor ((# factor)*)
    This means that # binds the result of factor on the left with factor on the right.
    
    So in a % b # c:
    - a is a hash_expr (which is a factor)
    - b # c is parsed as b # c (since # is right associative, and there's only one #)
    - So a % (b # c)
    
    In a # b % c:
    - a is a factor
    - b % c is parsed as b % c (since % is right associative)
    - So a # (b % c)
    
    This seems consistent with "higher level binds tighter" and "same level, right associative".
    
    Let me also consider: a % b % c.
    mod_expr -> hash_expr ((% hash_expr)*)
    This is right associative, so a % (b % c).
    
    a # b # c:
    hash_expr -> factor ((# factor)*)
    Right associative, so a # (b # c).
    
    Now let me implement this with a recursive descent parser.
    
    I'll use a token stream. Tokens are:
    - NUMBER: non-negative integer
    - '+', '-', ... wait, the spec says operands are non-negative. But ! is prefix negation.
    - '!', '(', ')', '+', '/', '%', '#'
    
    Let me tokenize first, then parse.
    
    Actually, let me just parse directly from the string with an index.
    """
    
    class Parser:
        def __init__(self, s: str):
            self.s = s
            self.pos = 0
            self.n = len(s)
        
        def skip_whitespace(self):
            while self.pos < self.n and self.s[self.pos] == ' ':
                self.pos += 1
        
        def peek(self):
            self.skip_whitespace()
            if self.pos < self.n:
                return self.s[self.pos]
            return None
        
        def advance(self):
            self.skip_whitespace()
            if self.pos >= self.n:
                raise ValueError("Unexpected end of input")
            ch = self.s[self.pos]
            self.pos += 1
            return ch
        
        def expect(self, ch: str):
            c = self.advance()
            if c != ch:
                raise ValueError(f"Expected '{ch}', got '{c}'")
            return c
        
        def parse_number(self) -> int:
            self.skip_whitespace()
            if self.pos >= self.n or not self.s[self.pos].isdigit():
                raise ValueError("Expected a number")
            start = self.pos
            while self.pos < self.n and self.s[self.pos].isdigit():
                self.pos += 1
            return int(self.s[start:self.pos])
        
        def parse_factor(self) -> int:
            self.skip_whitespace()
            if self.pos >= self.n:
                raise ValueError("Unexpected end of input, expected factor")
            
            ch = self.s[self.pos]
            
            if ch == '!':
                self.pos += 1
                val = self.parse_factor()
                return -val
            elif ch == '(':
                self.pos += 1
                val = self.parse_expr()
                self.expect(')')
                return val
            elif ch.isdigit():
                return self.parse_number()
            else:
                raise ValueError(f"Unexpected character '{ch}'")
        
        def parse_hash_expr(self) -> int:
            # hash_expr -> factor ((# factor)*)
            # # is right associative, level 3
            left = self.parse_factor()
            self.skip_whitespace()
            while self.pos < self.n and self.s[self.pos] == '#':
                self.pos += 1  # consume '#'
                right = self.parse_factor()
                # a # b: a divided by b, rounded towards zero
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # Python's int division rounds towards negative infinity, but we need towards zero
                # trunc(a / b)
                left = int(left / right)
                self.skip_whitespace()
            return left
        
        def parse_mod_expr(self) -> int:
            # mod_expr -> hash_expr ((% hash_expr)*)
            # % is right associative, level 3
            left = self.parse_hash_expr()
            self.skip_whitespace()
            while self.pos < self.n and self.s[self.pos] == '%':
                self.pos += 1  # consume '%'
                right = self.parse_hash_expr()
                # a % b: |a - b|
                left = abs(left - right)
                self.skip_whitespace()
            return left
        
        def parse_div_expr(self) -> int:
            # div_expr -> mod_expr ((/ mod_expr)*)
            # / is right associative, level 2
            left = self.parse_mod_expr()
            self.skip_whitespace()
            while self.pos < self.n and self.s[self.pos] == '/':
                self.pos += 1  # consume '/'
                right = self.parse_mod_expr()
                # a / b: remainder of a / b with the sign of a
                # a - b * trunc(a / b)
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # trunc(a / b)
                trunc_ab = int(left / right)
                left = left - right * trunc_ab
                self.skip_whitespace()
            return left
        
        def parse_add_expr(self) -> int:
            # add_expr -> div_expr ((+ div_expr)*)
            # + is left associative, level 1
            left = self.parse_div_expr()
            self.skip_whitespace()
            while self.pos < self.n and self.s[self.pos] == '+':
                self.pos += 1  # consume '+'
                right = self.parse_div_expr()
                # a + b: remainder of a / b with the sign of b
                # a - b * floor(a / b)
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                # floor(a / b)
                import math
                floor_ab = math.floor(left / right)
                left = left - right * floor_ab
                self.skip_whitespace()
            return left
        
        def parse_expr(self) -> int:
            val = self.parse_add_expr()
            self.skip_whitespace()
            if self.pos < self.n:
                raise ValueError(f"Leftover token at position {self.pos}: '{self.s[self.pos]}'")
            return val
    
    if not expr or expr.strip() == '':
        raise ValueError("Empty expression")
    
    parser = Parser(expr)
    return parser.parse_expr()
```