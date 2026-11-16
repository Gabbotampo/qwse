def do_algebra(operator, operand):
    """
    Given two lists operator, and operand. The first list has basic algebra operations, and 
    the second list is a list of integers. Use the two given lists to build the algebric 
    expression and return the evaluation of this expression.

    The basic algebra operations:
    Addition ( + ) 
    Subtraction ( - ) 
    Multiplication ( * ) 
    Floor division ( // ) 
    Exponentiation ( ** ) 

    Example:
    operator['+', '*', '-']
    array = [2, 3, 4, 5]
    result = 2 + 3 * 4 - 5
    => result = 9

    Note:
        The length of operator list is equal to the length of operand list minus one.
        Operand is a list of of non-negative integers.
        Operator list has at least one operator, and operand list has at least two operands.

    """
    # Map operator strings to their corresponding functions
    ops = {
        '+': lambda a, b: a + b,
        '-': lambda a, b: a - b,
        '*': lambda a, b: a * b,
        '//': lambda a, b: a // b,
        '**': lambda a, b: a ** b,
    }
    
    # We need to respect operator precedence:
    # Exponentiation has highest precedence, then multiplication and floor division,
    # then addition and subtraction.
    # We can process the expression in multiple passes or build an AST.
    # A simple approach: repeatedly apply operators in order of precedence.
    
    # Let's create a list of (operand, operator) pairs and process them.
    # We'll use a stack-based approach similar to evaluating expressions.
    
    # First, handle exponentiation (highest precedence among the given ops)
    # Then multiplication and floor division (same precedence, left to right)
    # Then addition and subtraction (same precedence, left to right)
    
    # We can do this by scanning the operand and operator lists multiple times.
    
    # Let's convert to a list of values and operators
    values = list(operand)
    ops_list = list(operator)
    
    # Pass 1: Exponentiation (**)
    i = 0
    while i < len(ops_list):
        if ops_list[i] == '**':
            a = values[i]
            b = values[i + 1]
            result = ops['**'](a, b)
            values[i] = result
            values.pop(i + 1)
            ops_list.pop(i)
            # Don't increment i, as we need to check the same position again
        else:
            i += 1
    
    # Pass 2: Multiplication and Floor Division (*, //) - left to right
    i = 0
    while i < len(ops_list):
        if ops_list[i] in ('*', '//'):
            a = values[i]
            b = values[i + 1]
            result = ops[ops_list[i]](a, b)
            values[i] = result
            values.pop(i + 1)
            ops_list.pop(i)
            # Don't increment i
        else:
            i += 1
    
    # Pass 3: Addition and Subtraction (+, -) - left to right
    i = 0
    while i < len(ops_list):
        if ops_list[i] in ('+', '-'):
            a = values[i]
            b = values[i + 1]
            result = ops[ops_list[i]](a, b)
            values[i] = result
            values.pop(i + 1)
            ops_list.pop(i)
            # Don't increment i
        else:
            i += 1
    
    return values[0]
