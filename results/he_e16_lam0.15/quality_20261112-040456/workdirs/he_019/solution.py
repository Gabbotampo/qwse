from typing import List
from functools import reduce

def sort_numbers(numbers: str) -> str:
    """ Input is a space-delimited string of numberals from 'zero' to 'nine'.
    Valid choices are 'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight' and 'nine'.
    Return the string with numbers sorted from smallest to largest
    >>> sort_numbers('three one five')
    'one three five'
    """
    number_map = {
        'zero': 0,
        'one': 1,
        'two': 2,
        'three': 3,
        'four': 4,
        'five': 5,
        'six': 6,
        'seven': 7,
        'eight': 8,
        'nine': 9
    }
    
    def convert_to_num(word: str) -> int:
        return number_map[word]
    
    def compare(a: str, b: str) -> int:
        return number_map[a] - number_map[b]
    
    words = numbers.split()
    sorted_words = sorted(words, key=lambda x: number_map[x])
    return ' '.join(sorted_words)
