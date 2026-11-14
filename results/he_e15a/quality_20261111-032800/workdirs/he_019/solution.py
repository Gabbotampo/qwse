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
    # Split the input string into individual number words
    words = numbers.split()
    # Convert each word to its corresponding Number enum value
    number_values = [Number[word].value for word in words]
    # Sort the numbers based on their numeric value
    sorted_indices = sorted(range(len(number_values)), key=lambda i: number_values[i])
    # Extract the sorted words based on the sorted indices
    sorted_words = [words[i] for i in sorted_indices]
    # Join the sorted words into a space-delimited string and return
    return ' '.join(sorted_words)
