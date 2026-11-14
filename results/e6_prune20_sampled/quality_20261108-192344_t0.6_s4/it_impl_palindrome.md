Approccio: La funzione verifica se una stringa è palindroma filtrando solo lettere e cifre e ignorando distinzioni tra maiuscole e minuscole. Questo è fatto confrontando la stringa con il suo inverso.

```python
def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the filtered string is equal to its reverse
    return filtered == filtered[::-1]
```