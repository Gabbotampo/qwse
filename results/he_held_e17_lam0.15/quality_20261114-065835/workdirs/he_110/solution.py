from collections import deque

def exchange(lst1, lst2):
    """In this problem, you will implement a function that takes two lists of numbers,
    and determines whether it is possible to perform an exchange of elements
    between them to make lst1 a list of only even numbers.
    There is no limit on the number of exchanged elements between lst1 and lst2.
    If it is possible to exchange elements between the lst1 and lst2 to make
    all the elements of lst1 to be even, return "YES".
    Otherwise, return "NO".
    For example:
    exchange([1, 2, 3, 4], [1, 2, 3, 4]) => "YES"
    exchange([1, 2, 3, 4], [1, 5, 3, 4]) => "NO"
    It is assumed that the input lists will be non-empty.
    """
    # Count the number of odd elements in lst1 and the number of even elements in lst2
    odd_count = sum(1 for x in lst1 if x % 2 != 0)
    even_count = sum(1 for x in lst2 if x % 2 == 0)
    
    # If there are not enough even elements in lst2 to replace the odd elements in lst1, return "NO"
    if odd_count > even_count:
        return "NO"
    
    # Use a deque to simulate the exchange process
    queue = deque(lst1)
    even_elements = [x for x in lst2 if x % 2 == 0]
    
    # Try to replace odd elements in lst1 with even elements from lst2
    while queue:
        current = queue.popleft()
        if current % 2 != 0:
            # If there are even elements left in lst2, replace it
            if even_elements:
                queue.append(even_elements.pop())
            else:
                return "NO"
    
    return "YES"
