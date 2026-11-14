from typing import Dict

def fib4(n: int) -> int:
    """The Fib4 number sequence is a sequence similar to the Fibbonacci sequence that's defined as follows:
    fib4(0) -> 0
    fib4(1) -> 0
    fib4(2) -> 2
    fib4(3) -> 0
    fib4(n) -> fib4(n-1) + fib4(n-2) + fib4(n-3) + fib4(n-4).
    Please write a function to efficiently compute the n-th element of the fib4 number sequence.  Do not use recursion.
    """
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    
    # Base cases
    if n == 0:
        return 0
    elif n == 1:
        return 0
    elif n == 2:
        return 2
    elif n == 3:
        return 0
    
    # Initialize a dictionary to store computed values
    fib_cache: Dict[int, int] = {0: 0, 1: 0, 2: 2, 3: 0}
    
    # Iterate from 4 to n to compute fib4(n)
    for i in range(4, n + 1):
        next_val = fib_cache[i - 1] + fib_cache[i - 2] + fib_cache[i - 3] + fib_cache[i - 4]
        fib_cache[i] = next_val
    
    return fib_cache[n]
