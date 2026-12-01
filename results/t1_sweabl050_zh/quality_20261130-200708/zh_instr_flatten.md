```python
def flatten(nested):
    """
    Flatten a nested list into a 1D list, preserving order.
    Only expands lists, not strings, tuples, or dicts.
    Uses iterative approach to handle deep nesting (no recursion).
    Does not modify the input.
    """
    result = []
    # Use a stack to process elements iteratively
    # Stack contains elements to process; we push in reverse order to maintain order
    stack = [nested]
    
    while stack:
        item = stack.pop()
        if isinstance(item, list):
            # Push elements in reverse order so they are processed left-to-right
            for elem in reversed(item):
                stack.append(elem)
        else:
            result.append(item)
    
    # Since we popped from stack and appended, we need to reverse the result
    # because the last element processed is the first one in the original order
    result.reverse()
    return result
```