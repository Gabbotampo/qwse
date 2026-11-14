from typing import List

def find_max(words: List[str]) -> str:
    max_unique = -1
    result = ""
    for word in words:
        unique_chars = len(set(word))
        if unique_chars > max_unique:
            max_unique = unique_chars
            result = word
        elif unique_chars == max_unique:
            if word < result:
                result = word
    return result
