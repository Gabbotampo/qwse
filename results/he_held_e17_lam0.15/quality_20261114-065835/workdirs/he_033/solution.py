from typing import List

def sort_third(l: List[int]) -> List[int]:
    """This function takes a list l and returns a list l' such that
    l' is identical to l in the indicies that are not divisible by three, while its values at the indicies that are divisible by three are equal
    to the values of the corresponding indicies of l, but sorted.
    >>> sort_third([1, 2, 3])
    [1, 2, 3]
    >>> sort_third([5, 6, 3, 4, 8, 9, 2])
    [2, 6, 3, 4, 8, 9, 5]
    """
    # Extract elements at indices divisible by three
    indices_divisible_by_three = [i for i in range(len(l)) if i % 3 == 0]
    values_divisible_by_three = [l[i] for i in indices_divisible_by_three]
    # Sort the extracted values
    values_divisible_by_three.sort()
    # Rebuild the list with sorted values at the correct positions
    result = l.copy()
    for idx, pos in enumerate(indices_divisible_by_three):
        result[pos] = values_divisible_by_three[idx]
    return result
