**Approccio:**  
Per verificare se una stringa è palindroma, si rimuovono tutti i caratteri non alfanumerici e si ignorano le differenze tra maiuscole e minuscole. Successivamente, si confronta la stringa modificata con il suo inverso.

---

```python
def is_palindrome(s: str) -> bool:
    # Filtra solo caratteri alfanumerici e converte in lowercase
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa filtrata con il suo inverso
    return filtered == filtered[::-1]
```