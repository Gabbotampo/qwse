```python
def flatten(nested):
    """
    Flatten a deeply nested list into a 1D list, preserving order.
    Only expands list types, not strings, tuples, or dicts.
    Uses an iterative approach to avoid recursion depth issues.
    Does not modify the input.
    """
    result = []
    # Use a stack to process elements iteratively
    # Each element in the stack is either a value or a list to be expanded
    stack = [nested]
    
    while stack:
        current = stack.pop()
        
        # If current is a list, push its elements in reverse order so that
        # left-to-right order is preserved when popped
        if isinstance(current, list):
            # Push elements in reverse order
            for item in reversed(current):
                stack.append(item)
        else:
            result.append(current)
    
    # Since we popped from the stack, the result is in reverse order of discovery
    # But because we pushed in reverse, let's verify:
    # Actually, let's think again. We start with [nested] on stack.
    # Pop nested (a list), push its items in reverse. So if nested = [1, [2, 3], 4],
    # we push 4, then [2,3], then 1. Stack: [4, [2,3], 1]
    # Pop 1 -> result = [1]
    # Pop [2,3] -> push 3, 2. Stack: [4, 3, 2]
    # Pop 2 -> result = [1, 2]
    # Pop 3 -> result = [1, 2, 3]
    # Pop 4 -> result = [1, 2, 3, 4]
    # That's correct! No need to reverse.
    
    return result
```