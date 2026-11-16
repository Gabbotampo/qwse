```python
def flatten(nested):
    """
    Flatten a deeply nested list into a 1D list, preserving order.
    Only expands list types, not strings, tuples, or dicts.
    Uses an iterative approach with a stack to handle deep nesting (>2000 levels).
    Does not modify the input.
    """
    result = []
    # Stack stores iterators; we push iterators onto the stack
    # Start with an iterator over the top-level list
    stack = [iter([nested])]
    
    while stack:
        try:
            item = next(stack[-1])
            # If the item is a list, push its iterator onto the stack
            if isinstance(item, list):
                stack.append(iter(item))
            else:
                result.append(item)
        except StopIteration:
            stack.pop()
    
    return result
```