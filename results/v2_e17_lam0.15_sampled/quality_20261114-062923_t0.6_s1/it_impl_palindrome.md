**Approccio:**  
Per verificare se una stringa è palindroma, si rimuovono tutti i caratteri non alfanumerici e si ignorano le differenze di maiuscole e minuscole. Successivamente, si confronta la stringa ottenuta con il suo inverso. Se sono uguali, la stringa è palindroma.

```python
def is_palindrome(s: str) -> bool:
    # Rimuovi caratteri non alfanumerici e converte in minuscolo
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
```