import math
from typing import List, Tuple

class Token:
    def __init__(self, type: str, value: str):
        self.type = type
        self.value = value
    def __repr__(self):
        return f"Token({self.type}, {self.value})"

def tokenize(expr: str) -> List[Token]:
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
            tokens.append(Token('NUMBER', expr[i:j]))
            i = j
        elif c == '!':
            tokens.append(Token('!', '!'))
            i += 1
        elif c == '(':
            tokens.append(Token('(', '('))
            i += 1
        elif c == ')':
            tokens.append(Token(')', ')'))
            i += 1
        elif c == '#':
            tokens.append(Token('#', '#'))
            i += 1
        elif c == '*':
            tokens.append(Token('*', '*'))
            i += 1
        elif c == '&':
            tokens.append(Token('&', '&'))
            i += 1
        elif c == '@':
            tokens.append(Token('@', '@'))
            i += 1
        else:
            raise ValueError(f"Unknown character: {c}")
    return tokens

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def peek(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token('EOF', '')
    
    def consume(self, expected_type: str = None) -> Token:
        token = self.peek()
        if expected_type and token.type != expected_type:
            raise ValueError(f"Expected {expected_type}, got {token.type}")
        self.pos += 1
        return token
    
    def parse(self) -> int:
        if not self.tokens:
            raise ValueError("Empty expression")
        
        result = self.parse_expr()
        
        if self.pos < len(self.tokens):
            raise ValueError(f"Leftover token: {self.peek()}")
        
        return result
    
    def parse_expr(self) -> int:
        # Expr -> Term { @ Term }
        # @ is right-associative
        left = self.parse_term()
        
        while self.peek().type == '@':
            self.consume()
            right = self.parse_expr() # Right recursion for right-associativity
            left = abs(left - right)
        
        return left
    
    def parse_term(self) -> int:
        # Term -> Factor { (# | * | &) Factor }
        # #, *, & are left-associative
        left = self.parse_factor()
        
        while self.peek().type in ('#', '*', '&'):
            op = self.consume().type
            right = self.parse_factor()
            
            if op == '#':
                # a # b = a - b * floor(a / b)
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = left - right * math.floor(left / right)
            elif op == '*':
                # a * b = a - b * trunc(a / b)
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = left - right * int(left / right)
            elif op == '&':
                left = left + right
        
        return left
    
    def parse_factor(self) -> int:
        # Factor -> ! Factor | ( Expr ) | Number
        token = self.peek()
        
        if token.type == '!':
            self.consume()
            val = self.parse_factor()
            return -val
        
        if token.type == '(':
            self.consume()
            val = self.parse_expr()
            if self.peek().type != ')':
                raise ValueError("Unbalanced parentheses")
            self.consume()
            return val
        
        if token.type == 'NUMBER':
            self.consume()
            return int(token.value)
        
        raise ValueError("Missing operand")

def evaluate(expr: str) -> int:
    if not expr or expr.strip() == '':
        raise ValueError("Empty expression")
    
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
    
    parser = Parser(tokens)
    return parser.parse()
