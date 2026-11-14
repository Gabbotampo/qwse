The issue is in the `lexer.rs` file. The code correctly reads multi-digit numbers, but the `lex` function has a bug in the loop that increments `i`. The loop increments `i` inside the digit reading block, but then it also increments `i` again after the loop, causing it to skip characters.

Here is the fixed version of `lexer.rs`:

FILE: lexer.rs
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
            while i + 1 < b.len() && (b[i + 1] as char).is_ascii_digit() {
                i += 1;
            }
            out.push(Tok::Num(s[st..i].parse().unwrap_or(0)));
        } else {
            match c {
                '+' => out.push(Tok::Plus),
                '-' => out.push(Tok::Minus),
                '*' => out.push(Tok::Star),
                '(' => out.push(Tok::LParen),
                ')' => out.push(Tok::RParen),
                _ => {}
            }
        }
        i += 1;
    }
    out
}
```