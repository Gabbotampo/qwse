Looking at this problem, I need to build a recursive descent parser with the following grammar (lowest to highest precedence):

- Level 1 (`+`): left-associative, `a + b = a - b * floor(a/b)`
- Level 2 (`/`): right-associative, `a / b = a - b * trunc(a/b)`  
- Level 3 (`%`, `#`): right-associative, `|a-b|` and `trunc(a/b)`
- `!`: prefix negation, binds tightest before parentheses

Let me trace through the key operations:
- `a + b` (level 1, left): `a - b * floor(a/b)` — this is like Python's `%` but with sign of b
- `a / b` (level 2, right): `a - b * trunc(a/b)` — this is like Python's `%` but with sign of a
- `a % b` (level 3, right): `|a - b|`
- `a # b` (level 3, right): `trunc(a/b)`

```python
def evaluate(expr: str) -> int:
    tokens = tokenize(expr)
    pos = [0]
    
    def current():
        if pos[0] < len(tokens):
            return tokens[pos[0]]
        return None
    
    def consume():
        t = tokens[pos[0]]
        pos[0] += 1
        return t
    
    def parse_expr():
        return parse_add()
    
    def parse_add():
        left = parse_div()
        while current() == '+':
            consume()
            right = parse_div()
            left = left - right * (left // right if (left ^ right) >= 0 or left % right == 0 else (left // right) - 1)
            # Actually, let me use the formula: a + b = a - b * floor(a/b)
            # floor(a/b) in Python is just a // b
            left = left - right * (left // right)
        return left
    
    def parse_div():
        left = parse_mod()
        if current() == '/':
            consume()
            right = parse_mod()
            # a / b = a - b * trunc(a/b)
            trunc = int(left / right)
            return left - right * trunc
        return left
    
    def parse_mod():
        left = parse_hash()
        if current() == '%':
            consume()
            right = parse_hash()
            return abs(left - right)
        return left
    
    def parse_hash():
        left = parse_neg()
        if current() == '#':
            consume()
            right = parse_neg()
            if right == 0:
                raise ZeroDivisionError("division by zero")
            return int(left / right)
        return left
    
    def parse_neg():
        if current() == '!':
            consume()
            operand = parse_neg()
            return -operand
        return parse_primary()
    
    def parse_primary():
        t = current()
        if t is None:
            raise ValueError("missing operand")
        if t == '(':
            consume()
            result = parse_expr()
            if current() != ')':
                raise ValueError("unbalanced parentheses")
            consume()
            return result
        if isinstance(t, int):
            consume()
            return t
        raise ValueError(f"unknown character: {t}")
    
    result = parse_expr()
    if pos[0] < len(tokens):
        raise ValueError("leftover token")
    return result


def tokenize(expr: str):
    if not expr or not expr.strip():
        raise ValueError("empty string")
    
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in '0123456789':
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        elif c in '!()#+/%':
            tokens.append(c)
            i += 1
        else:
            raise ValueError(f"unknown character: {c}")
    return tokens
```

Wait, I need to be more careful about the `+` operator. Let me re-read:

`a + b` = the remainder of a / b with the sign of b = `a - b * floor(a / b)`

In Python, `a // b` is floor division, so `a + b = a - b * (a // b)`.

Let me verify: `5 + 3 = 5 - 3 * floor(5/3) = 5 - 3 * 1 = 2`
And `5 % 3 = 2` in Python... but wait, the sign should be of b (positive), so yes, 2.

`-5 + 3 = -5 - 3 * floor(-5/3) = -5 - 3 * (-2) = -5 + 6 = 1`
Python: `-5 % 3 = 1` ✓

`5 + (-3) = 5 - (-3) * floor(5/-3) = 5 - (-3) * (-2) = 5 - 6 = -1`
Python: `5 % (-3) = -1` ✓

`-5 + (-3) = -5 - (-3) * floor(-5/-3) = -5 - (-3) * 1 = -5 + 3 = -2`
Python: `-5 % (-3) = -2` ✓

Good, so `a + b = a - b * (a // b)` which is exactly Python's `a % b`... wait no, Python's `a % b` has the sign of b, which matches! So `a + b` is actually Python's modulo operator.

And `a / b = a - b * trunc(a/b)` which has the sign of a. In Python, `a - b * (a // b)` has sign of b, but `a % b` in Python also has sign of b. The operator with sign of a would be... let me think. `trunc(a/b)` in Python is `int(a/b)`. So `a / b = a - b * int(a/b)`.

Let me verify: `5 / 3 = 5 - 3 * 1 = 2` (sign of a, positive)
`-5 / 3 = -5 - 3 * (-1) = -5 + 3 = -2` (sign of a, negative)
`5 / (-3) = 5 - (-3) * (-1) = 5 - 3 = 2` (sign of a, positive)
`-5 / (-3) = -5 - (-3) * 1 = -5 + 3 = -2` (sign of a, negative)

This is like C's `%` operator! In C, `5 % 3 = 2`, `-5 % 3 = -2`, `5 % -3 = 2`, `-5 % -3 = -2`. Yes!

So the mapping is:
- `+` → Python's `%` (sign of divisor)
- `/` → C's `%` (sign of dividend)
- `%` → `abs(a - b)`
- `#` → `trunc(a / b)`

Let me rewrite more cleanly:

```python
def evaluate(expr: str) -> int:
    tokens = tokenize(expr)
    pos = [0]
    
    def current():
        return tokens[pos[0]] if pos[0] < len(tokens) else None
    
    def consume():
        t = tokens[pos[0]]
        pos[0] += 1
        return t
    
    def parse_expr():
        return parse_add()
    
    def parse_add():
        left = parse_div()
        while current() == '+':
            consume()
            right = parse_div()
            # a + b = a - b * floor(a/b), sign of b
            left = left - right * (left // right)
        return left
    
    def parse_div():
        left = parse_mod()
        if current() == '/':
            consume()
            right = parse_mod()
            # a / b = a - b * trunc(a/b), sign of a
            trunc = int(left / right)
            left = left - right * trunc
        return left
    
    def parse_mod():
        left = parse_hash()
        if current() == '%':
            consume()
            right = parse_hash()
            return abs(left - right)
        return left
    
    def parse_hash():
        left = parse_neg()
        if current() == '#':
            consume()
            right = parse_neg()
            if right == 0:
                raise ZeroDivisionError("division by zero")
            return int(left / right)
        return left
    
    def parse_neg():
        if current() == '!':
            consume()
            return -parse_neg()
        return parse_primary()
    
    def parse_primary():
        t = current()
        if t is None:
            raise ValueError("missing operand")
        if t == '(':
            consume()
            result = parse_expr()
            if current() != ')':
                raise ValueError("unbalanced parentheses")
            consume()
            return result
        if isinstance(t, int):
            consume()
            return t
        raise ValueError(f"unknown character: {t}")
    
    result = parse_expr()
    if pos[0] < len(tokens):
        raise ValueError("leftover token")
    return result


def tokenize(expr: str):
    if not expr or not expr.strip():
        raise ValueError("empty string")
    
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in '0123456789':
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        elif c in '!()#+/%':
            tokens.append(c)
            i += 1
        else:
            raise ValueError(f"unknown character: {c}")
    return tokens
```

Hmm wait, I should double-check the associativity. Level 3 (`%`, `#`) is right-associative. Level 2 (`/`) is right-associative. Level 1 (`+`) is left-associative.

For right-associative operators, in a recursive descent parser, we don't loop — we just check once and recurse. For left-associative, we loop.

Looking at my code:
- `parse_add` loops for `+` → left-associative ✓
- `parse_div` checks once for `/` → right-associative ✓
- `parse_mod` checks once for `%` → right-associative ✓
- `parse_hash` checks once for `#` → right-associative ✓

Good. Let me also verify `!!3`:
- `parse_neg` sees `!`, consumes, calls `parse_neg`
- Inner `parse_neg` sees `!`, consumes, calls `parse_neg`
- Innermost `parse_neg` sees `3`, calls `parse_primary`, returns 3
- Middle returns `-3`
- Outer returns `-(-3) = 3` ✓

Let me also think about edge cases:
- Empty string → ValueError ✓
- Unknown character → ValueError ✓
- Missing operand (e.g., `+`) → ValueError (parse_div calls parse_mod which calls parse_hash which calls parse_neg which calls parse_primary which sees None) ✓
- Unbalanced parentheses → ValueError ✓
- Leftover token → ValueError ✓
- Zero divisor → ZeroDivisionError ✓

One thing: the problem says "negative exponent" should raise ValueError. But I don't see any exponentiation operator in the language! Let me re-read... No, there's no `^` or `**` operator. Maybe this is a red herring or applies if someone tries to use `-` as a unary minus? But the spec says `!` is the only prefix operator. A negative number like `-5` would be malformed since `-` is not a recognized token. So that would raise ValueError for unknown character.

Actually wait, let me re-read: "for a negative exponent". There's no exponent operator. This might be a mistake in the problem, or perhaps it's referring to something I'm missing. Since there's no exponent operator in the language, I'll just make sure negative numbers aren't supported (which they aren't — `-5` would fail on the `-` character).

Let me finalize the code.

```python
def evaluate(expr: str) -> int:
    tokens = tokenize(expr)
    pos = [0]
    
    def current():
        return tokens[pos[0]] if pos[0] < len(tokens) else None
    
    def consume():
        t = tokens[pos[0]]
        pos[0] += 1
        return t
    
    def parse_expr():
        return parse_add()
    
    def parse_add():
        left = parse_div()
        while current() == '+':
            consume()
            right = parse_div()
            left = left - right * (left // right)
        return left
    
    def parse_div():
        left = parse_mod()
        if current() == '/':
            consume()
            right = parse_mod()
            trunc = int(left / right)
            left = left - right * trunc
        return left
    
    def parse_mod():
        left = parse_hash()
        if current() == '%':
            consume()
            right = parse_hash()
            return abs(left - right)
        return left
    
    def parse_hash():
        left = parse_neg()
        if current() == '#':
            consume()
            right = parse_neg()
            if right == 0:
                raise ZeroDivisionError("division by zero")
            return int(left / right)
        return left
    
    def parse_neg():
        if current() == '!':
            consume()
            return -parse_neg()
        return parse_primary()
    
    def parse_primary():
        t = current()
        if t is None:
            raise ValueError("missing operand")
        if t == '(':
            consume()
            result = parse_expr()
            if current() != ')':
                raise ValueError("unbalanced parentheses")
            consume()
            return result
        if isinstance(t, int):
            consume()
            return t
        raise ValueError(f"unknown character: {t}")
    
    result = parse_expr()
    if pos[0] < len(tokens):
        raise ValueError("leftover token")
    return result


def tokenize(expr: str):
    if not expr or not expr.strip():
        raise ValueError("empty string")
    
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in '0123456789':
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        elif c in '!()#+/%':
            tokens.append(c)
            i += 1
        else:
            raise ValueError(f"unknown character: {c}")
    return tokens
```

Actually, I realize I should double-check one more thing. The problem says `!` binds tighter than every binary operator. In my grammar, `parse_neg` is called before any binary operator parsing, so `!` does bind tighter. And `!!3` works because `parse_neg` is recursive.

Let me also verify `3 # 0` raises ZeroDivisionError. Yes, in `parse_hash`, we check `if right == 0`.

And `3 / 0` raises ZeroDivisionError. In `parse_div`, `int(3/0)` would raise ZeroDivisionError naturally.

And `3 % 0` — `abs(3-0) = 3`, no division by zero. But wait, should `%` raise ZeroDivisionError for zero divisor? The problem says "Raise ZeroDivisionError when a division or remainder has a zero divisor." The `%` operator here is defined as `|a-b|`, which doesn't involve division. But the problem says "remainder" should raise. Hmm, but `a % b = |a-b|` doesn't actually do any division. I think the intent is that if the operator conceptually involves division/remainder, zero divisor should raise. Since `|a-b|` doesn't divide, I'll leave it as is. But let me re-read...

"Raise ZeroDivisionError when a division or remainder has a zero divisor."

The `%` operator is described as `|a - b|`, which is not a remainder operation in the traditional sense. The `/` operator is described as "the remainder of a / b with the sign of a", which is a remainder operation. So `/` with zero divisor should raise, which it does (via `int(left/right)`).

I think my solution is correct. Let me submit it.

Actually, one more concern: `int(left / right)` for large integers. In Python, `left / right` produces a float, which could lose precision for very large integers. But the problem says "All arithmetic is exact integer arithmetic." So I should avoid float division.

For truncation towards zero with integers:
```python
trunc = left // right if (left ^ right) >= 0 or left % right == 0 else left // right - 1
```

Wait, that's complicated. A simpler approach:
```python
trunc = abs(left) // abs(right)
if (left < 0) != (right < 0):
    trunc = -trunc
```

Or even simpler, using Python's `math.trunc`:
```python
import math
trunc = math.trunc(left / right)
```

But `left / right` still uses float. For exact integer