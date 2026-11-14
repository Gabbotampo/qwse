**Approccio:**  
Per verificare se una stringa è palindroma, consideriamo solo caratteri alfanumerici e ignoriamo la differenza tra maiuscole e minuscole. Trasformiamo la stringa in minuscolo e rimuoviamo tutti i caratteri non alfanumerici. Successivamente, confrontiamo la stringa modificata con il suo inverso.

```python
import re

def is_palindrome(s: str) -> bool:
    # Rimuoviamo tutti i caratteri non alfanumerici e convertiamo in minuscolo
    cleaned = re.sub(r'[^a-z0-9]', '', s.lower())
    # Confrontiamo la stringa con il suo inverso
    return cleaned == cleaned[::-1]
```