def is_palindrome(s: str) -> bool:
    # Filtra solo caratteri alfanumerici e converte in minuscolo
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa con il suo inverso
    return cleaned == cleaned[::-1]
