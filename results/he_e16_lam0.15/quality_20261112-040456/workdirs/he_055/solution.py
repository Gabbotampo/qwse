from typing import Dict

def fib(n: int) -> int:
    """Return n-th Fibonacci number.
    >>> fib(10)
    55
    >>> fib(1)
    1
    >>> fib(8)
    21
    """
    if n <= 0:
        raise ValueError("n must be a positive integer")
    memo: Dict[int, int] = {}
    def helper(k: int) -> int:
        if k in memo:
            return memo[k]
        if k == 1 or k == 2:
            return 1
        result = helper(k - 1) + helper(k - 2)
        memo[k] = result
        return result
    return helper(n)
