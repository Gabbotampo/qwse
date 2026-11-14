**Approccio:**  
Per verificare se una stringa è palindroma, consideriamo solo i caratteri alfanumerici e ignoriamo la distinzione tra maiuscole e minuscole. Trasformiamo la stringa in minuscolo e rimuoviamo tutti i caratteri non alfanumerici. Successivamente, confrontiamo la stringa modificata con il suo inverso.

---

```python
def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the filtered string is equal to its reverse
    return filtered == filtered[::-1]
```