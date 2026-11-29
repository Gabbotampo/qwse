To solve this problem, we need to parse and evaluate a custom integer expression language. The language has specific operators with defined precedence and associativity, as well as a prefix negation operator `~`.

### Analysis of Operators and Precedence

The problem defines three levels of binary operators:
1.  **Level 3 (Highest)**: `+` (larger of a and b), Left Associative.
2.  **Level 2**: `/` (floor division), `-` (addition), Right Associative.
3.  **Level 1 (Lowest)**: `$` (absolute difference), Right Associative.

Note: The prompt mentions "remainder" in the error condition for zero divisor, but the operator table only lists `/` for division. Usually, remainder is `%`. However, looking at the table, only `/` is listed as a binary operator besides `+`, `-`, `$`. The prompt says "Raise ZeroDivisionError when a division or remainder has a zero divisor." Since `%` is not in the operator list, we assume `/` is the only division-like operator. Wait, standard Python `/` is float, `//` is integer floor. The prompt says "a divided by b, rounded towards negative infinity". This is exactly Python's `//` operator behavior for integers, *except* Python's `//` rounds towards negative infinity. Let's verify: `-7 // 2 = -4` (towards -inf). `7 // 2 = 3`. This matches "rounded towards negative infinity".

Let's re-read carefully: "Binary operators (a higher level binds tighter...)".
Level 3: `+`
Level 2: `/`, `-`
Level 1: `$`

Precedence order (highest to lowest):
1. `+`
2. `/`, `-`
3. `$`

Associativity:
- `+`: Left
- `/`: Right
- `-`: Right
- `$`: Right

Prefix `~`: Binds tighter than every binary operator. `~~3` is 3. This implies `~` is unary negation. In standard math, `~3` usually means `-3`. Let's assume `~x` evaluates to `-x`.

### Parsing Strategy

We can use a recursive descent parser or a shunting-yard algorithm. Given the specific precedence and associativity, a recursive descent parser structured by precedence levels is often clearer.

We need to handle tokens: integers, `+`, `/`, `-`, `$`, `~`, `(`, `)`.
Whitespace is ignored.

**Grammar Structure:**
We define non-terminals based on precedence levels.
Lowest precedence is Level 1 (`$`).
Next is Level 2 (`/`, `-`).
Highest is Level 3 (`+`).
Then atoms (numbers, `~`, parentheses).

Let's define the parsing functions:
1.  `parse_expr()`: Handles Level 1 (`$`).
2.  `parse_add_sub()`: Handles Level 2 (`/`, `-`). Note: `/` and `-` are at the same level but Right Associative.
3.  `parse_plus()`: Handles Level 3 (`+`). Left Associative.
4.  `parse_atom()`: Handles numbers, `~`, and parenthesized expressions.

**Wait, let's look at the associativity again.**
Level 2 operators are `/` and `-`.
- `/`: Right Associative.
- `-`: Right Associative.

If they are at the same level and both right associative, how do we parse `a / b - c`?
Usually, mixed associativity at the same level is tricky.
Standard right associativity for `a OP b OP c` means `a OP (b OP c)`.
If we have `a / b - c`, and both are right associative, it parses as `a / (b - c)`?
Or does "same level share its associativity" mean we pick one?
The table says:
`/`: level 2, right.
`-`: level 2, right.

If I write `a / b / c`, it is `a / (b / c)`.
If I write `a - b - c`, it is `a - (b - c)`.
What about `a / b - c`?
In many languages, operators of the same precedence are parsed according to their associativity. If they are all right-associative, the chain is grouped to the right.
So `a / b - c` would be `a / (b - c)`?
Let's check the definition of `-`: "a + b".
So `a - b` is `a + b`.
And `/` is floor division.

Let's refine the grammar.
We can treat the expression as a sequence of terms separated by `$` (Level 1).
Since `$` is right associative: `a $ b $ c` = `a $ (b $ c)`.
Wait, right associative means the *last* operator binds loosest? No.
Right associative: `a OP b OP c` -> `a OP (b OP c)`.
Left associative: `a OP b OP c` -> `(a OP b) OP c`.

For Level 1 (`$`):
`parse_level1()` should parse a `level2` expression, then look for `$`.
If found, it parses the *rest* as a `level2` expression recursively?
Standard right-associative recursive descent:
```python
def parse_level1():
    left = parse_level2()
    while peek() == '$':
        consume('$')
        # Right associative: the right operand is parsed recursively from the current state?
        # No, for right associativity, we usually do:
        # value = left OP parse_level1() ?? 
        # Let's stick to standard shunting yard or explicit precedence climbing.
```

Actually, precedence climbing is easier for mixed associativity.
But let's look at the levels again.
Level 3: `+` (Left)
Level 2: `/` (Right), `-` (Right)
Level 1: `$` (Right)

This implies:
`+` binds tightest.
`/` and `-` bind next.
`$` binds loosest.

Example: `3 + 4 $ 5`.
`+` is higher than `$`. So `(3 + 4) $ 5` = `7 $ 5` = `|7 - 5| = 2`.
If it were `$` higher, `3 + (4 $ 5)` = `3 + 1 = 4` (since `-` is add? No `+` is max. `-` is add. `$` is abs diff).
Wait, `-` operator value is `a + b`.
So `3 - 4` is `3 + 4 = 7`.

Let's define the hierarchy clearly.
`Expr` -> `Term1` { `$` `Term1` }  (Right assoc? No, standard left assoc loop is `(a $ b) $ c`. Right assoc is `a $ (b $ c)`.
The prompt says `$` is Right Associative.
So `a $ b $ c` = `a $ (b $ c)`.

`Term1` -> `Term2` { (`/` | `-`) `Term2` } ?
No, `/` and `-` are Level 2. `+` is Level 3.
So `+` binds tighter than `/` and `-`.
`a + b / c` -> `(a + b) / c`?
Level 3 is higher than Level 2. Yes.
So `+` is evaluated before `/`.

Let's build the parser from lowest precedence to highest.

**Level 1: `$` (Right Associative)**
An expression at this level consists of `Level2` expressions separated by `$`.
Because it is right associative:
`E = L2 $ L2 $ L2` parses as `L2_1 $ (L2_2 $ L2_3)`.
We can implement this by parsing the first `L2`, then if we see `$`, we parse the *remainder* of the expression as a single right-hand side?
Actually, for right associativity in recursive descent:
```python
def parse_level1():
    left = parse_level2()
    if peek() == '$':
        consume('$')
        right = parse_level1() # Recurse for right associativity? 
        # Wait, if we recurse into parse_level1, we allow more $ on the right.
        # a $ b $ c
        # parse_level1 calls parse_level2 for 'a'.
        # sees '$'. consumes.
        # calls parse_level1 for the rest "b $ c".
        #   parse_level1 calls parse_level2 for 'b'.
        #   sees '$'. consumes.
        #   calls parse_level1 for "c".
        #     parse_level1 calls parse_level2 for 'c'.
        #     no '$'. returns c.
        #   returns b $ c.
        # returns a $ (b $ c).
        # This works for right associativity.
        return abs(left - right)
    return left
```
Wait, `abs(a - b)` is the value of `a $ b`.

**Level 2: `/` and `-` (Right Associative)**
Operators: `/` (floor div), `-` (add).
Both are Right Associative.
This means `a / b - c` is `a / (b - c)`?
And `a - b / c` is `a - (b / c)`?
And `a / b / c` is `a / (b / c)`?
And `a - b - c` is `a - (b - c)` = `a + (b + c)`?

Let's verify "Right Associative" definition.
`a OP b OP c` -> `a OP (b OP c)`.
Yes.

So, `parse_level2()` should handle a chain of `/` and `-`.
Since they are right associative, we can't use a simple left-associative loop.
We need to parse the first operand, then if we see an operator, we parse the *rest* recursively?
But there are two operators.
Standard way for right associative chain:
```python
def parse_level2():
    # Parse the first term (which is Level 3)
    left = parse_level3()
    
    # Check for operator
    op = peek()
    if op in ('/', '-'):
        consume(op)
        # Right associative: the right operand is the result of parsing the rest of the level2 chain?
        # No, the right operand is a Level 3 expression? 
        # No, in `a / b - c`, `b` is followed by `-`.
        # If we parse right side as `parse_level2()`, we get `b - c` (if right assoc).
        # Then `a / (b - c)`.
        # This matches right associativity for the whole chain.
        
        # However, we must be careful. 
        # `parse_level2` expects to consume a full chain.
        # If we call `parse_level2` for the right side, it will consume `b`, see `-`, consume `-`, parse `c`, return `b - c` (conceptually).
        # Then we apply `/` between `left` and that result.
        
        right = parse_level2()
        
        if op == '/':
            if right == 0:
                raise ZeroDivisionError
            return floor_div(left, right)
        elif op == '-':
            # Value is a + b
            return left + right
            
    return left
```
Wait, does `parse_level2` consume *all* subsequent `/` and `-`?
In the call `right = parse_level2()`, it will parse `b`. Then it sees `-`. It consumes `-`. Then it calls `parse_level3` for `c`. Then it checks for more `/` or `-`. If none, returns `c`?
No, the structure above:
```python
    op = peek()
    if op in ('/', '-'):
        consume(op)
        right = parse_level2() # This parses the REST of the chain?
```
If the input is `a / b - c`.
1. `parse_level2` called.
2. `left = parse_level3()` -> gets `a`.
3. `peek()` is `/`.
4. Consume `/`.
5. `right = parse_level2()`.
   Inside this recursive call:
   a. `left2 = parse_level3()` -> gets `b`.
   b. `peek()` is `-`.
   c. Consume `-`.
   d. `right2 = parse_level2()`.
      Inside this call:
      i. `left3 = parse_level3()` -> gets `c`.
      ii. `peek()` is end or `$` or `)`. Not `/` or `-`.
      iii. Returns `c`.
   e. Op was `-`. Value `left2 + right2` = `b + c`.
   f. Returns `b + c`.
6. Back in first call. Op was `/`.
7. Return `floor_div(a, b + c)`.

Result: `a / (b + c)`.
Original expression: `a / b - c`.
With right associativity for both, `a / b - c` should be `a / (b - c)`?
Wait. The operator `-` in this language means `a + b`.
So `b - c` evaluates to `b + c`.
So `a / (b - c)` evaluates to `a / (b + c)`.
My trace resulted in `a / (b + c)`.
This seems consistent with right associativity grouping to the right.

**Level 3: `+` (Left Associative)**
Operator `+`: value `max(a, b)`.
Left Associative.
`a + b + c` -> `(a + b) + c`.

```python
def parse_level3():
    left = parse_atom()
    while peek() == '+':
        consume('+')
        right = parse_atom() # Next atom? 
        # Wait, if we have `a + b + c`.
        # 1. left = a.
        # 2. See +. Consume.
        # 3. right = parse_atom() -> b.
        # 4. val = max(a, b).
        # 5. Loop again. Peek is +.
        # 6. Consume.
        # 7. right = parse_atom() -> c.
        # 8. val = max(val, c) = max(max(a,b), c).
        # This is correct for left associativity.
        
        # BUT, we must ensure `parse_atom` doesn't consume too much.
        # `parse_atom` handles numbers, ~, and ().
        # It does NOT handle binary operators.
        # So this is safe.
        left = max(left, right)
    return left
```

**Atom Parsing:**
Atoms are:
1. Integer literals.
2. `~` prefix negation. `~` binds tighter than everything.
   `~~3` -> `~(~3)` -> `-(-3) = 3`.
   `~3 + 4`. `~` binds tighter. `(-3) + 4`?
   Wait, `+` is `max`.
   So `max(-3, 4) = 4`.
   
   Structure for atom:
   - If `~`: consume `~`, parse atom recursively, return `-result`.
   - If `(`: consume `(`, parse expr, expect `)`.
   - If digit: parse integer.

```python
def parse_atom():
    token = peek()
    if token == '~':
        consume('~')
        val = parse_atom() # Recursive for ~~
        return -val
    elif token == '(':
        consume('(')
        val = parse_level1() # Full expression inside parens
        if peek() != ')':
            raise ValueError("Unbalanced parentheses")
        consume(')')
        return val
    elif token is a digit or starts with digit:
        return parse_number()
    else:
        raise ValueError(f"Unexpected token: {token}")
```

**Tokenization:**
We need a tokenizer that yields:
- `INT`: integer value
- `OP`: operator char (`+`, `/`, `-`, `$`, `~`, `(`, `)`)

Actually, `~` is a prefix operator. In the token stream, it's just a token `~`.
The parser logic handles `~` in `parse_atom`.

**Zero Division:**
`/` raises `ZeroDivisionError` if divisor is 0.
The prompt says "division or remainder". There is no remainder operator. We assume only `/`.

**ValueError Conditions:**
- Empty string.
- Unknown character.
- Missing operand (e.g., `+ 3` at start? Or `3 +`).
- Unbalanced parentheses.
- Leftover token (after parsing top level, we must be at end).
- Negative exponent? "for a negative exponent". There is no exponent operator in the list.
  Maybe this refers to something else? Or maybe I missed an operator?
  List: `+`, `/`, `-`, `$`, `~`.
  No `^` or `**`.
  Perhaps "negative exponent" is a distractor or applies if we were to extend?
  Or maybe `~` on a negative number? No, `~` is negation.
  I will ignore "negative exponent" as there is no exponent operator. If the input contains `^`, it's an "unknown character" -> ValueError.

**Implementation Details:**

We'll use a pointer/index into the string or a token list.
Let's tokenize first to handle whitespace and validation easily.

Tokens:
- Numbers: sequence of digits.
- Operators: `+`, `/`, `-`, `$`, `~`, `(`, `)`.
- Ignore whitespace.
- Unknown char -> ValueError.

State:
`tokens`: list of `(type, value)`.
`pos`: current index.

Functions:
`peek()`: returns token at `pos` or None.
`consume(expected=None)