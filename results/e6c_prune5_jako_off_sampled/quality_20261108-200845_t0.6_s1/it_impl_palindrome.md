**Approccio:**  
Per verificare se una stringa è palindroma, consideriamo solo caratteri alfanumerici (lettere e cifre) e ignoriamo la distinzione tra maiuscole e minuscole. Trasformiamo quindi la stringa in minuscolo e rimuoviamo tutti i caratteri non alfanumerici. Successivamente, confrontiamo la stringa ottenuta con il suo inverso.

---

```python
def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered = ''.join(c.lower() for c in s if c.isalnum())
    # Check if the filtered string is equal to its reverse
    return filtered == filtered[::-1]
```