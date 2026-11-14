import operator

def do_algebra(operator_list, operand_list):
    ops = {
        '+': operator.add,
        '-': operator.sub,
        '*': operator.mul,
        '//': operator.floordiv,
        '**': operator.pow
    }
    result = operand_list[0]
    for i in range(len(operator_list)):
        op = operator_list[i]
        next_operand = operand_list[i+1]
        result = ops[op](result, next_operand)
    return result
