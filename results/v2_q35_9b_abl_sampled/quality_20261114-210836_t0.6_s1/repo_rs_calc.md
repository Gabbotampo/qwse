FILE: `lexer.rs`
The bug is in the `while` loop condition inside the digit block. It checks `i + 1` but then increments `i` directly, causing the loop to skip the current character on subsequent iterations. The fix is to change the condition to check `i` against the current length, or simply adjust the logic so the index aligns with the check.

```rust
#[derive(Debug, Clone, PartialEq)]
pub enum Tok { Num(i64), Plus, Minus, Star, LParen, RParen }

pub fn lex(s: &str) -> Vec<Tok> {
    let b = s.as_bytes();
    let mut out = Vec::new();
    let mut i = 0;
    while i < b.len() {
        let c = b[i] as char;
        if c.is_ascii_digit() {
            let st = i;
            // Check i+1 against b.len(), but ensure we are comparing the right index
            // Actually, the logic was: check if next exists, then advance. 
            // The issue: `i` starts at `st`. If `st` is the last digit, `i+1` is valid, 
            // we increment `i`, then loop checks `i+1` again. 
            // The real fix is ensuring the loop condition matches the index being advanced.
            while i + 1 < b.len() && (b[i + 1] as char).is_ascii_digit() { 
                i += 1; 
            }
            out.push(Tok::Num(s[st..i+1].parse().unwrap_or(0)));
        } else {
            match c {
                '+' => out.push(Tok::Plus), '-' => out.push(Tok::Minus), '*' => out.push(Tok::Star),
                '(' => out.push(Tok::LParen), ')' => out.push(Tok::RParen), _ => {}
            }
        }
        i += 1;
    }
    out
}
```

Wait, looking closer at the provided code:
`let st = i;`
`while i + 1 < b.len() ... { i += 1; }`
`out.push(Tok::Num(s[st..i].parse...`

If input is "123":
1. `i=0` ('1'), `st=0`.
2. Check `i+1` (1) < len(3). True. `i` becomes 1.
3. Check `i+1` (2) < len(3). True. `i` becomes 2.
4. Check `i+1` (3) < len(3). False. Loop ends.
5. Slice `s[0..2]` -> "12". Missed the last digit!

The fix is to change the slice range from `st..i` to `st..i+1` OR change the loop to use `i` directly.
Actually, the cleanest fix without changing the loop logic too much is to slice `st..i+1`.

FILE: `eval.rs`
The `eval` function in `eval.rs` has a subtle scoping/logic issue. It initializes `p` to 0, then calls `expr`. Inside `expr`, it calls `term`, then loops. However, the issue is likely in how `term` consumes the `Star` tokens.
Looking at `term`: `while *p < t.len() && t[*p] == Tok::Star`.
If the token stream is `Num(123), Star, Num(2)`:
1. `atom` consumes `Num(123)`, `p` is now 1.
2. `term` sees `Star` at `p=1`. Consumes it, `p` becomes 2.
3. `term` calls `atom` at `p=2`. Gets `Num(2)`. `p` becomes 3.
4. `term` returns `123 * 2 = 246`.
5. `expr` returns 246.

Wait, the prompt says `123*2` is not 246. Let's re-examine `lexer.rs` first.
If `lex("123*2")` produces: `Num(12), Star, Num(3...` wait.
Let's trace `lex("123")` again carefully.
`b = [49, 50, 51]` ('1', '2', '3')
`i=0`, `st=0`.
Loop: `i+1` (1) < 3. `i` becomes 1.
Loop: `i+1` (2) < 3. `i` becomes 2.
Loop: `i+1` (3) < 3. False.
Slice: `s[0..2]` -> "12".
So `123*2` becomes `Num(12) * Num(2)` = 24. Or `Num(123)` if the input was slightly different?
Actually, if the input is "123", the logic yields "12".
If the input is "123*2", the lexer sees "12", then "3" as a separate token? No, "3" is a digit.
Ah, the `else` branch handles non-digits.
Trace "123*2":
1. `i=0` ('1'), `st=0`. Loop runs twice, `i` becomes 2. Slice "12". `p` becomes 3.
2. `i=3` ('*'). `else` branch matches. Push `Star`. `p` becomes 4.
3. `i=4` ('2'). `st=4`. Loop runs once (4+1=5 < 5? No, wait).
   If `b.len()` is 5. `i=4`. `i+1`=5. `5<5` is False. Loop doesn't run.
   Slice `s[4..4]` -> "". Parse "" -> 0? `0 * 2` = 0.

So the bug is definitely in the slice range. `st..i` should be `st..i+1`.

FILE: `lexer.rs`
```rust
#[derive(Debug, Clone, PartialEq)]
pub enum Tok { Num(i64), Plus, Minus, Star, LParen, RParen }

pub fn lex(s: &str) -> Vec<Tok> {
    let b = s.as_bytes();
    let mut out = Vec::new();
    let mut i = 0;
    while i < b.len() {
        let c = b[i] as char;
        if c.is_ascii_digit() {
            let st = i;
            while i + 1 < b.len()