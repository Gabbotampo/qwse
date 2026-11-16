```python
def rle_encode(s: str) -> str:
    if not s:
        return ""
    
    result = []
    current_char = s[0]
    count = 1
    
    for i in range(1, len(s)):
        if s[i] == current_char:
            count += 1
        else:
            result.append(f"{current_char}{count}")
            current_char = s[i]
            count = 1
    
    result.append(f"{current_char}{count}")
    return "".join(result)


def rle_decode(s: str) -> str:
    if not s:
        return ""
    
    result = []
    i = 0
    n = len(s)
    
    while i < n:
        # Collect the character(s) before the number
        # The character part can be multiple characters if they are not digits
        # But since input has no digits, the character is a single non-digit char
        # Actually, the character is everything before the trailing digits
        # Let's parse: find where the number starts
        # The number is at the end of each segment
        
        # Find the start of the number (last consecutive digits)
        j = i
        while j < n and not s[j].isdigit():
            j += 1
        
        char_part = s[i:j]
        
        # Now parse the number
        k = j
        while k < n and s[k].isdigit():
            k += 1
        
        num_str = s[j:k]
        count = int(num_str) if num_str else 1
        
        result.append(char_part * count)
        i = k
    
    return "".join(result)
```