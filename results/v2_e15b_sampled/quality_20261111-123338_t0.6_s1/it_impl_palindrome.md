Per verificare se una stringa è palindroma, consideriamo solo le lettere e le cifre, ignorando le differenze tra maiuscole e minuscole. L'approccio consiste nel rimuovere tutti i caratteri non alfanumerici e convertire la stringa in minuscolo, quindi confrontare la stringa con il suo inverso.

```python
def is_palindrome(s: str) -> bool:
    # Filtra solo lettere e cifre e converte in minuscolo
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa filtrata con il suo inverso
    return filtered == filtered[::-1]
```