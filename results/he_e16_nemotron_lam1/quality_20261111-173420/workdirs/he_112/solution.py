def reverse_delete(s,c):
    result_str = ''.join(char for char in s if char not in c)
    is_palindrome = result_str == result_str[::-1]
    return (result_str, is_palindrome)
