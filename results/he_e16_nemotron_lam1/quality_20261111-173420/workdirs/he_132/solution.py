from collections import deque

def is_nested(string):
    stack = deque()
    nested = False
    for char in string:
        if char == '[':
            stack.append(char)
        elif char == ']':
            if stack and stack[-1] == '[':
                stack.pop()
                if len(stack) > 0:
                    nested = True
            else:
                stack.append(char)
    return nested
