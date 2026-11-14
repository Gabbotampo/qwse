def anti_shuffle(s):
    import re
    from string import punctuation

    def sort_word(word):
        return ''.join(sorted(word))

    words = re.split(r'(\s+)', s)
    sorted_words = [sort_word(word) if word not in punctuation else word for word in words]
    return ''.join(sorted_words)
