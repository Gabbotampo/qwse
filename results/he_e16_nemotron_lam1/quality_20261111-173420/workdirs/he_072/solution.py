from collections import deque

def will_it_fly(q, w):
    def is_palindrome(lst):
        return lst == lst[::-1]
    
    balanced = is_palindrome(q)
    total = sum(q)
    return balanced and total <= w
