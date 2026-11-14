import math

def is_multiply_prime(a):
    """Write a function that returns true if the given number is the multiplication of 3 prime numbers
    and false otherwise.
    Knowing that (a) is less then 100. 
    Example:
    is_multiply_prime(30) == True
    30 = 2 * 3 * 5
    """
    def is_prime(n):
        if n < 2:
            return False
        for i in range(2, int(math.sqrt(n)) + 1):
            if n % i == 0:
                return False
        return True
    
    if a < 2:
        return False
    
    count = 0
    temp = a
    
    for i in range(2, int(math.sqrt(a)) + 1):
        while temp % i == 0:
            if is_prime(i):
                count += 1
                temp //= i
            else:
                return False
        if count > 3:
            return False
    
    if temp > 1:
        if is_prime(temp):
            count += 1
        else:
            return False
    
    return count == 3
