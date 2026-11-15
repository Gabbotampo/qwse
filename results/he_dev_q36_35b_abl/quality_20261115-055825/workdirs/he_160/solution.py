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
    # Map operator symbols to their corresponding functions
    op_map = {
        '+': lambda a, b: a + b,
        '-': lambda a, b: a - b,
        '*': lambda a, b: a * b,
        '//': lambda a, b: a // b,
        '**': lambda a, b: a ** b,
    }
    
    # We need to evaluate the expression with proper operator precedence.
    # The expression is built as: operand[0] op[0] operand[1] op[1] operand[2] ... op[n-1] operand[n]
    # We need to handle precedence: ** > * > // > + and - (with * and // having same precedence, left to right; + and - same, left to right)
    
    # Strategy: Use a two-pass approach or convert to a form that respects precedence.
    # Let's implement a simple precedence-based evaluation.
    
    # First, let's build a list of terms where each term is either a single operand or a group of operands connected by higher-precedence operators.
    # Precedence levels: ** = 3, * = 2, // = 2, + = 1, - = 1
    
    # We'll process the expression by handling higher precedence operators first.
    
    # Create a list of (value, operator) pairs, starting with the first operand.
    # Then we'll iteratively reduce based on precedence.
    
    # Let's use a stack-based approach similar to shunting-yard or simple two-stack evaluation.
    
    # Two stacks: one for values, one for operators
    values = []
    ops = []
    
    # Precedence mapping
    prec = {
        '+': 1,
        '-': 1,
        '*': 2,
        '//': 2,
        '**': 3,
    }
    
    # Push first operand
    values.append(operand[0])
    
    for i in range(len(operator)):
        op = operator[i]
        next_val = operand[i + 1]
        
        # While there is an operator on top of ops stack with greater or equal precedence
        # (for left-associative operators), apply it
        while ops and prec[ops[-1]] >= prec[op]:
            op_char = ops.pop()
            b = values.pop()
            a = values.pop()
            values.append(op_map[op_char](a, b))
        
        ops.append(op)
        values.append(next_val)
    
    # Apply remaining operators
    while ops:
        op_char = ops.pop()
        b = values.pop()
        a = values.pop()
        values.append(op_map[op_char](a, b))
    
    return values[0]
