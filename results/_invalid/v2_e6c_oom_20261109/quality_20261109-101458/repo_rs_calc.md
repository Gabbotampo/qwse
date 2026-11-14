The issue is in the `lexer.rs` file where the code is not correctly parsing multi-digit numbers. The loop that collects digits is not properly handling the index increment, leading to incorrect parsing of numbers.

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
            while i < b.len() && (b[i] as char).is_ascii_digit() { i += 1; }
            out.push(Tok::Num(s[st..i].parse().unwrap_or(0)));
        } else {
            match c {
                '+' => out.push(Tok::Plus), '-' => out.push(Tok::Minus), '*' => out.push(Tok::Star),
                '(' => out.push(Tok::LParen), ')' => out.push(Tok::RParen), _ => {}
            }
        }
    }
    out
}
```