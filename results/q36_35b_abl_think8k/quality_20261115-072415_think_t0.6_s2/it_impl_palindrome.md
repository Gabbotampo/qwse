

L'approccio consiste nel filtrare la stringa mantenendo solo i caratteri alfanumerici e confrontandoli direttamente in modo case-insensitive. Utilizzando due puntatori, uno che parte dall'inizio e uno dalla fine, si avanzano verso il centro saltando i caratteri non validi. Questo metodo garantisce un tempo di esecuzione lineare O(n) e uno spazio ausiliario costante O(1).

```python
def is_palindrome(s: str) -> bool:
    # Initialize two pointers at the start and end of the string
    left, right = 0, len(s) - 1
    
    while left < right:
        # Advance left pointer past non-alphanumeric characters
        while left < right and not s[left].isalnum():
            left += 1
        # Retreat right pointer past non-alphanumeric characters
        while left < right and not s[right].isalnum():
            right -= 1
            
        # Compare characters case-insensitively
        if s[left].lower() != s[right].lower():
            return False
            
        left += 1
        right -= 1
        
    return True
```