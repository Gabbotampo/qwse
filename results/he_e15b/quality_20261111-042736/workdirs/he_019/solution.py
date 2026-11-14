from typing import List
from enum import Enum

class Number(Enum):
    zero = 0
    one = 1
    two = 2
    three = 3
    four = 4
    five = 5
    six = 6
    seven = 7
    eight = 8
    nine = 9

def sort_numbers(numbers: str) -> str:
    """ Input is a space-delimited string of numberals from 'zero' to 'nine'.
    Valid choices are 'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight' and 'nine'.
    Return the string with numbers sorted from smallest to largest
    >>> sort_numbers('three one five')
    'one three five'
    """
    words = numbers.split()
    mapped = [Number[word].value for word in words]
    mapped.sort()
    sorted_words = [next(word for word in Number.__members__.values() if word.value == val) for val in mapped]
    return ' '.join(sorted_words.name for sorted_word in sorted_words)
