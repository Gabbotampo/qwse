L'approccio consiste nel filtrare la stringa originale per mantenere solo i caratteri alfanumerici, trasformando tutto in minuscolo per uniformare il caso, e quindi confrontando la versione pulita con la sua versione invertita. Infine, restituisco `True` se i due stringhe coincidono, altrimenti `False`.

```python
def is_palindrome(s: str) -> bool:
    # Filter characters that are alphanumeric and convert to lowercase
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Compare the cleaned string with its reverse
    return cleaned == cleaned[::-1]
```