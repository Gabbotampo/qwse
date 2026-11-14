def is_palindrome(s: str) -> bool:
    # Rimuovi caratteri non alfanumerici e converte in minuscole
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
