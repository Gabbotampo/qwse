**Approccio:**  
Per verificare se una stringa è palindroma, si rimuovono tutti i caratteri non alfanumerici e si ignorano le differenze di maiuscole e minuscole. Successivamente, si confronta la stringa modificata con il suo inverso.

```python
def is_palindrome(s: str) -> bool:
    # Filtra solo lettere e cifre e converte in minuscolo
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
```