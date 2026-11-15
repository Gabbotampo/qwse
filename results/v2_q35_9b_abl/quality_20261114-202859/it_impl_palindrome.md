L'approccio consiste nel filtrare la stringa originale per mantenere solo i caratteri alfanumerici, trasformando tutto in minuscolo per uniformare i casi, e poi confrontando la stringa risultante con il suo inverso. Se le due stringhe coincidono, la funzione restituisce `True`, altrimenti `False`.

```python
def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    
    # Compare the cleaned string with its reverse
    return cleaned == cleaned[::-1]
```