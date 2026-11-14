from typing import List

def find_max(words: List[str]) -> str:
    if not words:
        return ""
    max_unique = -1
    max_word = ""
    for word in words:
        unique_chars = len(set(word))
        if unique_chars > max_unique:
            max_unique = unique_chars
            max_word = word
        elif unique_chars == max_unique:
            if word < max_word:
                max_word = word
    return max_word
