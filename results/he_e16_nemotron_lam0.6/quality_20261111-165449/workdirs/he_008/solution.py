from typing import List, Tuple
from functools import reduce
from operator import add, mul

def sum_product(numbers: List[int]) -> Tuple[int, int]:
    """ For a given list of integers, return a tuple consisting of a sum and a product of all the integers in a list.
    Empty sum should be equal to 0 and empty product should be equal to 1.
    """
    total_sum = sum(numbers)
    product = reduce(mul, numbers, 1)
    return (total_sum, product)
