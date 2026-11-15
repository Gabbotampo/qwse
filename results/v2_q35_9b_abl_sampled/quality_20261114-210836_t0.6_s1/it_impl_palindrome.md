Per risolvere il problema, utilizzeremo due puntatori, uno all'inizio e uno alla fine della stringa, per scorrere i caratteri verso l'interno. In ogni iterazione, normalizzeremo i caratteri ignorando quelli che non sono lettere o cifre e trasformandoli in minuscolo; se i caratteri corrispondenti non coincidono, la funzione restituirà False, altrimenti tornerà True al termine del confronto.

```python
def is_palindrome(s: str) -> bool:
    left = 0
    right = len(s) - 1

    while left < right:
        # Move left pointer to the next valid character (letter or digit)
        while left < right and not s[left].isalnum():
            left += 1
        
        # Move right pointer to the previous valid character
        while left < right and not s[right].isalnum():
            right -= 1
        
        # Compare characters in lowercase; if they differ, it's not a palindrome
        if s[left].lower() != s[right].lower():
            return False
        
        left += 1
        right -= 1

    return True
```