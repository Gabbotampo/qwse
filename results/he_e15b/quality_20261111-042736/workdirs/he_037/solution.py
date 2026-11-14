from typing import List

def sort_even(l: List[int]) -> List[int]:
    """This function takes a list l and returns a list l' such that
    l' is identical to l in the odd indicies, while its values at the even indicies are equal
    to the values of the even indicies of l, but sorted.
    >>> sort_even([1, 2, 3])
    [1, 2, 3]
    >>> sort_even([5, 6, 3, 4])
    [3, 6, 5, 4]
    """
    even_indices = list(range(0, len(l), 2))
    even_values = [l[i] for i in even_indices]
    even_values.sort()
    result = l.copy()
    for i, val in zip(even_indices, even_values):
        result[i] = val
    return result
