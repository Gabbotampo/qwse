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
        i += 1;
    }
    out
}
```

FILE: eval.rs
```rust
use crate::lexer::Tok;

// expr := term (('+'|'-') term)* ; term := atom ('*' atom)* ; atom := Num | '(' expr ')'
pub fn eval(t: &[Tok]) -> i64 { let mut p = 0; expr(t, &mut p) }

fn expr(t: &[Tok], p: &mut usize) -> i64 {
    let mut v = term(t, p);
    while *p < t.len() {
        match t[*p] { 
            Tok::Plus => { *p += 1; v += term(t, p); }
            Tok::Minus => { *p += 1; v -= term(t, p); }
            _ => break }
    }
    v
}

fn term(t: &[Tok], p: &mut usize) -> i64 {
    let mut v = atom(t, p);
    while *p < t.len() && t[*p] == Tok::Star { 
        *p += 1; 
        v *= atom(t, p); 
    }
    v
}

fn atom(t: &[Tok], p: &mut usize) -> i64 {
    match t[*p].clone() {
        Tok::Num(n) => { *p += 1; n }
        Tok::LParen => { 
            *p += 1; 
            let v = expr(t, p); 
            *p += 1; 
            v 
        }
        _ => panic!("unexpected token"),
    }
}
```