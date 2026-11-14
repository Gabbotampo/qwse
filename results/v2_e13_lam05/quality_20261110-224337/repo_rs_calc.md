The issue is in the `lexer.rs` file. The problem occurs when parsing multi-digit numbers. The current implementation correctly identifies multi-digit numbers, but there's an off-by-one error in the indexing when extracting the substring.

Let me fix the lexer:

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

The fix is in the line `s[st..i+1]` instead of `s[st..i]`. The original code was missing the last digit because it was using `i` instead of `i+1` as the end index.