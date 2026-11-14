The issue lies in the `lex` function. The loop increments `i` by 1 in the digit handling block, but it also increments `i` by 1 outside of the block. This causes it to skip the last digit of multi-digit numbers.

Here is the fixed code:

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
            while i + 1 < b.len() && (b[i + 1] as char).is_ascii_digit() { i += 1; }
            out.push(Tok::Num(s[st..i + 1].parse().unwrap_or(0)));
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