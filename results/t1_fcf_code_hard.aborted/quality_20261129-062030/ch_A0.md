To solve this problem, we need to parse and evaluate a small integer expression language according to specific precedence and associativity rules.

### Analysis of Operators and Precedence

The problem defines four binary operators with specific levels and associativities:
1.  **Level 3 (Highest among binaries)**: `-` (max), `@` (add), `+` (remainder with sign of divisor). All are **right-associative**.
2.  **Level 1 (Lowest among binaries)**: `$` (subtraction). **Left-associative**.
3.  **Prefix `~`**: Binds tighter than every binary operator. This means it acts like a unary operator with higher precedence than any binary operator. `~~3` evaluates to `3` because `~` is negation. Wait, the prompt says "`~` is a prefix negation". Usually, negation flips the sign. `~3` would be `-3`. `~~3` would be `-(-3) = 3`. The prompt confirms `~~3` is 3.
4.  **Parentheses**: Standard grouping.

**Crucial Note on "Level" and "Right Associativity" for Level 3:**
The operators `-`, `@`, and `+` are all at Level 3 and are right-associative.
-   `a - b - c` with right associativity parses as `a - (b - c)`.
-   `a @ b @ c` parses as `a @ (b @ c)`.
-   `a + b + c` parses as `a + (b + c)`.
-   Mixed operators at the same level with right associativity: `a - b + c` parses as `a - (b + c)`.

**Crucial Note on Level 1 (`$`):**
-   `$` is Level 1.
-   Level 3 binds tighter than Level 1.
-   So `a $ b - c` parses as `a $ (b - c)`? No, standard precedence means higher level binds tighter.
    -   Expression: `10 $ 2 - 3`.
    -   `-` is Level 3. `$` is Level 1.
    -   The operand for `$` on the right is the result of the Level 3 expression `2 - 3`?
    -   Let's check standard parsing: In `A op1 B op2 C`, if `op1` has lower precedence than `op2`, it parses as `A op1 (B op2 C)`.
    -   Here `$` (L1) is lower than `-` (L3). So `10 $ 2 - 3` -> `10 $ (2 - 3)`.
    -   If we have `10 - 2 $ 3`, `-` (L3) is higher than `$` (L1). So it parses as `(10 - 2) $ 3`.

**Left Associativity for `$`:**
-   `a $ b $ c` -> `(a $ b) $ c`.

**Zero Division:**
-   The operator `+` is defined as `a - b * floor(a / b)`. This is effectively `a % b` but with the sign of the divisor `b` (Python's `%` operator already behaves this way: `a % b` has the sign of `b`).
-   We must raise `ZeroDivisionError` if `b == 0` in the `+` operator.
-   The prompt mentions "Raise ZeroDivisionError when a division or remainder has a zero divisor." The only operator involving division/remainder logic is `+`. The others are max, add, sub.

**Malformed Input:**
-   Empty string -> `ValueError`.
-   Unknown character -> `ValueError`.
-   Missing operand (e.g., `+ 1`, `1 +`, `(1`) -> `ValueError`.
-   Unbalanced parentheses -> `ValueError`.
-   Leftover token -> `ValueError`.
-   Negative exponent? The prompt mentions "negative exponent" in the ValueError list, but there is no exponentiation operator defined in the table. This might be a distractor or referring to a potential extension, but based on the current spec, we just need to handle the defined tokens. If an unknown token like `^` appears, it falls under "unknown character".

### Parser Design

We can use a recursive descent parser or a shunting-yard algorithm. Given the specific precedence and associativity, a recursive descent parser is often clearer for custom rules.

We need to handle tokens:
-   Integers
-   `~` (prefix)
-   `(`, `)`
-   `-`, `@`, `+`, `$`

**Tokenization:**
1.  Ignore whitespace.
2.  Read digits for integers.
3.  Read single char operators.

**Grammar:**
Let's define the grammar based on precedence levels.
Lowest level is `$` (Level 1, Left Assoc).
Next level is Level 3 (`-`, `@`, `+`, Right Assoc).
Highest level is Unary `~` and Parentheses/Atoms.

Actually, since Level 3 operators are right-associative, we need to be careful.
Standard precedence hierarchy:
1.  **Expr**: Handles `$` (Level 1).
    `Expr -> Term ($ Term)*` ?
    Wait, `$` is left associative.
    `Expr -> Term ($ Term)*` works for left associative low-precedence ops if `Term` handles higher precedence.
    
2.  **Term**: Handles Level 3 operators (`-`, `@`, `+`).
    These are Right Associative.
    `Term -> Factor ( ( - | @ | + ) Factor )*` ?
    No, right associativity means `a op b op c` is `a op (b op c)`.
    In recursive descent, right associativity is often handled by:
    `Term -> Factor ( ( - | @ | + ) Term )?`
    This creates a right-recursive structure.
    
    Let's verify: `a - b + c`.
    Parse `Term`:
    -   Get `Factor` -> `a`.
    -   Look ahead: `-` is a Level 3 op.
    -   Consume `-`.
    -   Recursively call `Term` for the rest `b + c`.
        -   Inside recursive `Term`:
        -   Get `Factor` -> `b`.
        -   Look ahead: `+` is a Level 3 op.
        -   Consume `+`.
        -   Recursively call `Term` for `c`.
            -   Inside deeper `Term`:
            -   Get `Factor` -> `c`.
            -   No more Level 3 ops. Return `c`.
        -   Compute `b + c` (using the `+` operator definition). Return result.
    -   Compute `a - (result)` (using the `-` operator definition).

    This structure `( ( - | @ | + ) Term )?` correctly implements right associativity for the chain.

3.  **Factor**: Handles `~` and Atoms (Numbers, Parentheses).
    `~` is prefix and binds tighter.
    `Factor -> ~ Factor | Atom`
    
4.  **Atom**:
    `Atom -> Number | ( Expr )`

**Refining the "Level 3" Right Associativity:**
The prompt says `-`, `@`, `+` are all Level 3 and Right Associative.
This implies they are all equal precedence and right-associative.
My grammar `Term -> Factor ( ( - | @ | + ) Term )?` treats them as a group.
Is `a - b @ c` parsed as `a - (b @ c)`? Yes.
Is `a @ b - c` parsed as `a @ (b - c)`? Yes.

**Refining `$` (Level 1, Left Associative):**
`Expr -> Term ($ Term)*`
This is standard left-associative parsing.
`10 $ 2 $ 3`
-   Parse `Term` -> `10`.
-   See `$`.
-   Parse `Term` -> `2`.
-   Compute `10 $ 2` = `10 - 2 = 8`.
-   See `$`.
-   Parse `Term` -> `3`.
-   Compute `8 $ 3` = `8 - 3 = 5`.
Result `(10 $ 2) $ 3`. Correct.

**Wait, what about mixing Level 3 and Level 1?**
`10 - 2 $ 3`
-   `Expr` calls `Term`.
-   `Term` parses `10 - 2`?
    -   `Factor` gets `10`.
    -   Sees `-`. Consumes `-`.
    -   Recurses `Term` for `2 $ 3`.
        -   `Factor` gets `2`.
        -   Sees `$`. `$` is NOT in `(- | @ | +)`.
        -   Returns `2`.
    -   Computes `10 - 2` (using `-` op). Result `10` (since `max(10,2)=10`).
    -   Returns `10`.
-   Back in `Expr`: Current value `10`.
-   Sees `$`.
-   Parses `Term` for `3`.
    -   `Factor` gets `3`.
    -   Returns `3`.
-   Computes `10 $ 3` = `10 - 3 = 7`.

Let's check the precedence logic manually.
`-` is Level 3. `$` is Level 1.
Higher level binds tighter.
So `2` is grouped with `-`? Or is `2 $ 3` grouped?
In `A op_high B op_low C`:
`op_high` binds A and B tighter. So `(A op_high B) op_low C`.
My trace: `(10 - 2) $ 3`. This matches.

In `10 $ 2 - 3`:
`-` is Level 3. `$` is Level 1.
`-` binds B and C tighter. So `A op_low (B op_high C)`.
Trace:
-   `Expr` calls `Term`.
-   `Term` parses `10`.
    -   `Factor` gets `10`.
    -   Next char is `$`. `$` is not in `(-|@|+)`.
    -   Returns `10`.
-   Back in `Expr`: Current `10`.
-   Sees `$`.
-   Parses `Term` for `2 - 3`.
    -   `Term` calls `Factor` -> `2`.
    -   Sees `-`. Consumes `-`.
    -   Recurses `Term` for `3`.
        -   `Factor` gets `3`.
        -   Returns `3`.
    -   Computes `2 - 3` (using `-` op: `max(2,3) = 3`).
    -   Returns `3`.
-   Computes `10 $ 3` = `10 - 3 = 7`.

Wait. `10 $ (2 - 3)`.
`2 - 3` using `-` (max) is `3`.
`10 $ 3` is `10 - 3 = 7`.

Let's check `10 - 3` using `-` (max) is `10`.
If it were `(10 - 3) $ ...`? No, the structure is `10 $ (2 - 3)`.
The result is 7.

Is this correct?
Precedence: `-` (L3) > `$` (L1).
Expression: `10 $ 2 - 3`.
Standard interpretation: The operand of `$` on the right is the result of the higher precedence expression `2 - 3`.
So `10 $ (2 - 3)`.
Yes.

**One Edge Case: `~` binding.**
`~` binds tighter than every binary operator.
`~3 - 2`.
Parsed as `(~3) - 2`.
`~3` is `-3`.
`-3 - 2` using `-` (max) is `max(-3, 2) = 2`.

My grammar:
`Expr` -> `Term` ...
`Term` -> `Factor` ...
`Factor` -> `~ Factor` | `Atom`.
So `~3` is parsed in `Factor`.
Then `Term` sees `-`.
It will try to parse right side.
Right side `Factor` gets `2`.
Compute `~3 - 2`?
Wait, the operator `-` in `Term` is the binary operator.
The structure is `Left (Op Right)`.
Left is `~3` (from first Factor).
Op is `-`.
Right is recursive `Term` for `2`.
Result `max(-3, 2) = 2`.
Correct.

**Implementation Details:**

1.  **Tokenizer**:
    -   Input string.
    -   Iterator over characters.
    -   Skip whitespace.
    -   If digit, parse full integer.
    -   If `~`, `(`, `)`, `-`, `@`, `+`, `$`, yield token.
    -   Else, raise ValueError.

2.  **Parser Class/Functions**:
    -   `parse_expr()`: Handles `$`.
    -   `parse_term()`: Handles `-`, `@`, `+` (Right assoc).
    -   `parse_factor()`: Handles `~` and Atoms.
    -   `parse_atom()`: Handles Number or `( expr )`.

3.  **Operators**:
    -   `op_minus(a, b)`: `max(a, b)`.
    -   `op_at(a, b)`: `a + b`.
    -   `op_plus(a, b)`: `a % b` (Python `%` has sign of divisor). Check `b != 0`.
    -   `op_dollar(a, b)`: `a - b`.
    -   `op_tilde(a)`: `-a`.

4.  **Error Handling**:
    -   `ZeroDivisionError` in `op_plus` if `b==0`.
    -   `ValueError` for malformed input (caught by tokenizer or parser logic like unexpected EOF or mismatched parens).

**Right Associativity Implementation in `parse_term`**:
```python
def parse_term():
    left = parse_factor()
    # Check for Level 3 operators
    while peek() in ('-', '@', '+'):
        op = next_token()
        # Right associative: recurse immediately for the right operand
        # But wait, standard right assoc recursion is:
        # value = left OP parse_term()
        # However, we need to consume the operator first.
        
        # Let's look at the structure:
        # Term -> Factor ( ( - | @ | + ) Term )?
        # If we have a chain a - b + c:
        # 1. Parse Factor -> a.
        # 2. See '-'.
        # 3. We need to evaluate 'a - (rest)'.
        #    'rest' is the result of parsing the Term starting at 'b'.
        
        right = parse_term() 
        # Note: parse_term will consume 'b' and potentially '+ c' recursively.
        # If it consumes '+ c', it returns b + c (evaluated).
        # Then we do a - (b+c).
        
        if op == '-':
            left = max(left, right)
        elif op == '@':
            left = left + right
        elif op == '+':
            if right == 0:
                raise ZeroDivisionError
            # Python's %: sign of divisor (right)
            left = left % right
            
    return left
```
Wait, does `parse_term` consume the *entire* right side chain?
Yes, because `parse_term` calls `parse_factor` then loops.
In `a - b + c`:
1. `parse_term` called.
2. `left` = `parse_factor()` -> `a`.
3. Peek is `-`. Enter loop.
4. `op` = `-`.
5. `right` = `parse_term()` (recursive call).
   - Inside recursive `parse_term`:
   - `left` = `parse_factor()` -> `b`.
   - Peek is `+`. Enter loop.
   - `op` = `+`.
   - `right` = `parse_term()` (deeper recursive call).
     - Inside deeper `parse_term`:
     - `left` = `parse_factor()` -> `c`.
     - Peek is end or `$` or `)`. Loop doesn't run.
     - Return `c`.
   - Back in middle call: `right` = `c`.
   - Op is `+`. `left` (which is `b`) becomes `b % c`.
   - Loop checks peek. If end, exit.
   - Return `b % c`.
6. Back in top call: `right` = `b % c`.
7. Op is `-`. `left` (which is `a`) becomes `max(a, b % c)`.
8. Loop checks peek. Exit.
9. Return `max(a, b % c)`.

This correctly implements `a - (b + c)` where `+` is the remainder op?
Wait, the operator in the middle was `+`.
The expression was `a - b + c`.
Parsed as `a - (b + c)`?
In my trace:
Top level op was `-`.
Right side was result of `b + c` (using `+` op).
So yes, `a - (b + c)`.
This matches right associativity for equal precedence operators.

**Left Associativity for `$` in `parse_expr`**:
```python
def parse_expr():
    left = parse_term()
    while peek() == '$':
        next_token() # consume $
        right = parse_term