```python
def evaluate(expr: str) -> int:
    """Evaluate a small integer expression string and return the result."""
    tokens = expr.replace(' ', '')
    if not tokens:
        raise ValueError('empty expression')
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def parse_operand():
        nonlocal pos
        if peek() is None:
            raise ValueError('missing operand')
        if tokens[pos] == '(':
            pos += 1
            value = parse_expression(0)
            if peek() != ')':
                raise ValueError('unbalanced parentheses')
            pos += 1
            return value
        if not tokens[pos].isdigit():
            raise ValueError('unknown character')
        end = pos
        while end < len(tokens) and tokens[end].isdigit():
            end += 1
        pos = end
        return int(tokens[pos - end: pos])

    def parse_expression(min_level):
        nonlocal pos
        # Prefix negation (~) binds tighter than every binary operator.
        if peek() == '~':
            pos += 1
            operand = parse_expression(4)
            return -operand
        left = parse_operand()
        while True:
            operator = peek()
            if operator is None or operator == ')' or operator == '~':
                return left
            if operator not in ('-', '@', '+', '$'):
                raise ValueError('unknown character')
            # Binary operators of the same level are right-associative.
            level = 3 if operator != '$' else 1
            if level < min_level:
                return left
            pos += 1
            right = parse_expression(level)
            if operator == '-':
                left = max(left, right)
            elif operator == '@':
                left = left + right
            elif operator == '+':
                if right == 0:
                    raise ZeroDivisionError('division by zero')
                left = left - right * (left // right)
            else:
                left = left - right
        return left

    value = parse_expression(0)
    if pos != len(tokens):
        raise ValueError('leftover token')
    return value
```