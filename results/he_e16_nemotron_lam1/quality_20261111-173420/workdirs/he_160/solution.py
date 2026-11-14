import operator

def do_algebra(operator, operand):
    ops = {
        '+': operator.add,
        '-': operator.sub,
        '*': operator.mul,
        '//': operator.floordiv,
        '**': operator.pow
    }
    expression = []
    for i, op in enumerate(operator):
        expr_part = ops[op](operand[i], operand[i+1])
        expression.append(expr_part)
    result = expression[0]
    for i in range(1, len(expression)):
        result = ops[operator[i-1]](result, expression[i])
    return result
