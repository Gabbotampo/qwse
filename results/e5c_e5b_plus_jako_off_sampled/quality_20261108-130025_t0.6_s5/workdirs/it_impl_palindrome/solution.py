import re

def is_palindrome(s: str) -> bool:
    # Rimuoviamo tutti i caratteri non alfanumerici e convertiamo in minuscolo
    cleaned = re.sub(r'[^a-z0-9]', '', s.lower())
    # Confrontiamo la stringa con il suo inverso
    return cleaned == cleaned[::-1]
