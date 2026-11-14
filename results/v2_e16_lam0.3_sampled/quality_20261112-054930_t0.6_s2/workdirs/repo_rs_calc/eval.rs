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
