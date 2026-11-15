def find_max(words):
    """Write a function that accepts a list of strings.
    The list contains different words. Return the word with maximum number
    of unique characters. If multiple strings have maximum number of unique
    characters, return the one which comes first in lexicographical order.

    find_max(["name", "of", "string"]) == "string"
    find_max(["name", "enam", "game"]) == "enam"
    find_max(["aaaaaaa", "bb" ,"cc"]) == ""aaaaaaa"
    """
    if not words:
        return ""

    def count_unique(s):
        return len(set(s))

    max_unique = -1
    result = ""

    for word in words:
        current_unique = count_unique(word)
        if current_unique > max_unique:
            max_unique = current_unique
            result = word
        elif current_unique == max_unique:
            if word < result:
                result = word

    return result
