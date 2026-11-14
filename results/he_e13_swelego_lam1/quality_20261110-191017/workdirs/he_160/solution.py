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
    # Import required for mathematical operations
    import operator as op
    
    # Check if inputs are valid
    if len(operator) != len(operand) - 1:
        raise ValueError("Length of operator list should be equal to length of operand list minus one.")
    
    if len(operator) < 1 or len(operand) < 2:
        raise ValueError("Operator list should have at least one element, and operand list should have at least two elements.")
    
    # Start with the first operand as the initial result
    result = operand[0]
    
    # Apply each operation with corresponding operand
    for i, op_symbol in enumerate(operator):
        operand_value = operand[i + 1]
        
        if op_symbol == '+':
            result += operand_value
        elif op_symbol == '-':
            result -= operand_value
        elif op_symbol == '*':
            result *= operand_value
        elif op_symbol == '//':
            result //= operand_value
        elif op_symbol == '**':
            result **= operand_value
        else:
            raise ValueError(f"Unknown operator: {op_symbol}")
    
    return result
