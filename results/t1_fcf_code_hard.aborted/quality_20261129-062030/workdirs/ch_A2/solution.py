def parse_level1():
    left = parse_level2()
    while peek() == '$':
        consume('$')
        # Right associative: the right operand is parsed recursively from the current state?
        # No, for right associativity, we usually do:
        # value = left OP parse_level1() ?? 
        # Let's stick to standard shunting yard or explicit precedence climbing.
