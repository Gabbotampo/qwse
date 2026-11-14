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
    even_indices = [l[i] for i in range(len(l)) if i % 2 == 0]
    even_indices_sorted = sorted(even_indices)
    result = []
    even_idx = 0
    for i in range(len(l)):
        if i % 2 == 0:
            result.append(even_indices_sorted[even_idx])
            even_idx += 1
        else:
            result.append(l[i])
    return result
