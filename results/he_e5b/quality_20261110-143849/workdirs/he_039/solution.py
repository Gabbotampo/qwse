from typing import Generator, List
import math

def is_prime(num: int) -> bool:
    """Check if a number is prime."""
    if num < 2:
        return False
    for i in range(2, int(math.sqrt(num)) + 1):
        if num % i == 0:
            return False
    return True

def fibonacci_generator() -> Generator[int, None, None]:
    """Generate Fibonacci numbers."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

def prime_fib(n: int) -> int:
    """
    prime_fib returns n-th number that is a Fibonacci number and it's also prime.
    """
    count = 0
    for fib_num in fibonacci_generator():
        if is_prime(fib_num):
            count += 1
            if count == n:
                return fib_num
