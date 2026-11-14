def is_palindrome(s: str) -> bool:
    # Rimuovi tutti i caratteri non alfanumerici e converte in minuscolo
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
