from typing import Dict

def fibfib(n: int) -> int:
    """The FibFib number sequence is a sequence similar to the Fibbonacci sequence that's defined as follows:
    fibfib(0) == 0
    fibfib(1) == 0
    fibfib(2) == 1
    fibfib(n) == fibfib(n-1) + fibfib(n-2) + fibfib(n-3).
    Please write a function to efficiently compute the n-th element of the fibfib number sequence.
    >>> fibfib(1)
    0
    >>> fibfib(5)
    4
    >>> fibfib(8)
    24
    """
    memo: Dict[int, int] = {0: 0, 1: 0, 2: 1}
    
    def helper(k: int) -> int:
        if k in memo:
            return memo[k]
        memo[k] = helper(k-1) + helper(k-2) + helper(k-3)
        return memo[k]
    
    return helper(n)
