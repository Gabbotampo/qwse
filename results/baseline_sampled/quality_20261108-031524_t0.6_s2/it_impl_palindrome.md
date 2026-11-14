**Approccio:**  
Per verificare se una stringa è palindroma, si rimuovono tutti i caratteri non alfanumerici e si ignorano le differenze tra maiuscole e minuscole. Successivamente, si confronta la stringa pulita con il suo inverso.

```python
import re

def is_palindrome(s: str) -> bool:
    # Rimuovi tutti i caratteri non alfanumerici e converte in minuscolo
    cleaned = re.sub(r'[^a-z0-9]', '', s.lower())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
```