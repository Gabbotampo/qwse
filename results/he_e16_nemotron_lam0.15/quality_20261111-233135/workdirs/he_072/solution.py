from typing import List

def will_it_fly(q: List[int], w: int) -> bool:
    '''
    Write a function that returns True if the object q will fly, and False otherwise.
    The object q will fly if it's balanced (it is a palindromic list) and the sum of its elements is less than or equal the maximum possible weight w.
    '''
    # Check if the list is a palindrome
    if q != q[::-1]:
        return False
    
    # Calculate the sum of the elements
    total_weight = sum(q)
    
    # Check if the total weight is less than or equal to the maximum possible weight
    return total_weight <= w
