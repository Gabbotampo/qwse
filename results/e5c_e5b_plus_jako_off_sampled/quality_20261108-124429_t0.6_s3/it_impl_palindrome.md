**Approccio:**  
Per verificare se una stringa è palindroma, consideriamo solo caratteri alfanumerici e ignoriamo la distinzione tra maiuscole e minuscole. Trasformiamo la stringa in minuscolo e rimuoviamo tutti i caratteri non alfanumerici. Successivamente, confrontiamo la stringa modificata con il suo inverso.

```python
def is_palindrome(s: str) -> bool:
    # Filtra solo caratteri alfanumerici e converte in minuscolo
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
```