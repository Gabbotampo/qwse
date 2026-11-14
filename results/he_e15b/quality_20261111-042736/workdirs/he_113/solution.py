def odd_count(lst):
    """Given a list of strings, where each string consists of only digits, return a list.
    Each element i of the output should be "the number of odd elements in the
    string i of the input." where all the i's should be replaced by the number
    of odd digits in the i'th string of the input.
    """
    result = []
    for i, s in enumerate(lst):
        odd_digits = sum(1 for c in s if int(c) % 2 == 1)
        template = "the number of odd elements {}n the str{}ng {} of the {}nput."
        result.append(template.format(odd_digits, odd_digits, odd_digits, odd_digits))
    return result
