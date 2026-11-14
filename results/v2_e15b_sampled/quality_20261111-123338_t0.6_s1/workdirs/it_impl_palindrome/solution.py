def is_palindrome(s: str) -> bool:
    # Filtra solo lettere e cifre e converte in minuscolo
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Confronta la stringa filtrata con il suo inverso
    return filtered == filtered[::-1]
