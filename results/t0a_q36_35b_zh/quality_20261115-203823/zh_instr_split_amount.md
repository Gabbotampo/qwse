```python
def split_amount(total_cents: int, n: int) -> list[int]:
    if n < 1:
        raise ValueError("n must be at least 1")
    if total_cents < 0:
        raise ValueError("total_cents must be non-negative")
    
    base = total_cents // n
    remainder = total_cents % n
    
    result = [base] * n
    for i in range(remainder):
        result[i] += 1
    
    return result
```