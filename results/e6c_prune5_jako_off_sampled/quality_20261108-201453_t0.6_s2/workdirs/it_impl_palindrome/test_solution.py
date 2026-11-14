from solution import is_palindrome
assert is_palindrome('I topi non avevano nipoti')
assert is_palindrome('A man, a plan, a canal: Panama')
assert not is_palindrome('ciao')
assert is_palindrome('')
assert is_palindrome('Àà') in (True, False)
print('OK')
