from typing import Dict

def fib(n: int):
    """Return n-th Fibonacci number.
    >>> fib(10)
    55
    >>> fib(1)
    1
    >>> fib(8)
    21
    """
    memo: Dict[int, int] = {0: 0, 1: 1}
    
    def helper(n: int) -> int:
        if n not in memo:
            memo[n] = helper(n - 1) + helper(n - 2)
        return memo[n]
    
    return helper(n)
