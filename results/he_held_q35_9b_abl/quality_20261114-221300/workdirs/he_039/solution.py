def prime_fib(n: int):
    """
    prime_fib returns n-th number that is a Fibonacci number and it's also prime.
    >>> prime_fib(1)
    2
    >>> prime_fib(2)
    3
    >>> prime_fib(3)
    5
    >>> prime_fib(4)
    13
    >>> prime_fib(5)
    89
    """
    def is_prime(num: int) -> bool:
        if num < 2:
            return False
        if num == 2:
            return True
        if num % 2 == 0:
            return False
        i = 3
        while i * i <= num:
            if num % i == 0:
                return False
            i += 2
        return True

    if n <= 0:
        return 1  # Or handle as needed, but sequence usually starts at 1 for n=1

    fib_a, fib_b = 1, 1
    count = 0
    current = 1

    while True:
        if is_prime(current):
            count += 1
            if count == n:
                return current
        # Generate next Fibonacci number
        fib_a, fib_b = fib_b, fib_a + fib_b
        current = fib_b
