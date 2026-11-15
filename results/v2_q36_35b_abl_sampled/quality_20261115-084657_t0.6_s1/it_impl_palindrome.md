L'approccio consiste nel filtrare la stringa originale per mantenere solo lettere e cifre, convertendo tutto in minuscolo per ignorare la differenza tra maiuscole e minuscole. Successivamente, si verifica se la stringa filtrata è uguale al suo inverso, il che conferma che è un palindromo.

```python
def is_palindrome(s: str) -> bool:
    # Filter only alphanumeric characters and convert to lowercase
    filtered = [char.lower() for char in s if char.isalnum()]
    # Check if the filtered list is equal to its reverse
    return filtered == filtered[::-1]
```