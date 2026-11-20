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
    
    # Append the last character group
    result.append(f"{current_char}{count}")
    
    return "".join(result)


def rle_decode(s: str) -> str:
    if not s:
        return ""
    
    result = []
    i = 0
    n = len(s)
    
    while i < n:
        # Extract the character (could be multi-byte in Python, but we treat as single unit)
        # Find where the digits start
        j = i + 1
        while j < n and s[j].isdigit():
            j += 1
        
        char = s[i]
        count_str = s[i+1:j] if j > i + 1 else "1"
        count = int(count_str)
        
        result.append(char * count)
        i = j
    
    return "".join(result)
```