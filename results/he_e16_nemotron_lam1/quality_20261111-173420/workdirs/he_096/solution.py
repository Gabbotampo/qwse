import math

def count_up_to(n):
    """Implement a function that takes a non-negative integer and returns an array of the first n
    integers that are prime numbers and less than n.
    """
    def is_prime(num):
        if num < 2:
            return False
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                return False
        return True

    result = []
    candidate = 2
    while len(result) < n and candidate < n:
        if is_prime(candidate):
            result.append(candidate)
        candidate += 1
    return result
