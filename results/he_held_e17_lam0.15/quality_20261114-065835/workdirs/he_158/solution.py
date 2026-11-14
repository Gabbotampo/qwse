from typing import List

def find_max(words: List[str]) -> str:
    """Write a function that accepts a list of strings.
    The list contains different words. Return the word with maximum number
    of unique characters. If multiple strings have maximum number of unique
    characters, return the one which comes first in lexicographical order.

    find_max(["name", "of", "string"]) == "string"
    find_max(["name", "enam", "game"]) == "enam"
    find_max(["aaaaaaa", "bb" ,"cc"]) == "aaaaaaa"
    """
    if not words:
        return ""
    
    # Calculate the number of unique characters for each word
    unique_counts = [(len(set(word)), word) for word in words]
    
    # Find the maximum unique count
    max_unique = max(unique_counts, key=lambda x: x[0])[0]
    
    # Filter words with max unique count and sort lexicographically
    candidates = [word for count, word in unique_counts if count == max_unique]
    candidates.sort()
    
    return candidates[0]
