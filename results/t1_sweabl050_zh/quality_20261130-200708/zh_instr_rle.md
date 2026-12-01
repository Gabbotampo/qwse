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
        # The character is everything before the digits
        # Find where the digits start
        j = i
        while j < n and not s[j].isdigit():
            j += 1
        char = s[i:j]
        # Now collect the digits
        k = j
        while k < n and s[k].isdigit():
            k += 1
        count = int(s[j:k])
        result.append(char * count)
        i = k
    return "".join(result)
```