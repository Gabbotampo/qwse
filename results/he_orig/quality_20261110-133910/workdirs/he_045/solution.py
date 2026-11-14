from typing import Union

def triangle_area(a: Union[float, int], h: Union[float, int]) -> float:
    """Given length of a side and high return area for a triangle.
    >>> triangle_area(5, 3)
    7.5
    """
    return (a * h) / 2
