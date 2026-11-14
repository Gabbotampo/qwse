def is_palindrome(s: str) -> bool:
    # Rimuovi caratteri non alfanumerici e converte in minuscolo
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa con il suo contrario
    return cleaned == cleaned[::-1]
