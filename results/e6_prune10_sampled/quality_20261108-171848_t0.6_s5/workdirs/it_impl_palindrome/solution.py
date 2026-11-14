def is_palindrome(s: str) -> bool:
    # Rimuovi caratteri non alfanumerici e converte in minuscole
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
