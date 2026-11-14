mod lexer;
mod eval;
fn calc(s: &str) -> i64 { eval::eval(&lexer::lex(s)) }
fn main() {
    assert_eq!(calc("2+3*4"), 14);
    assert_eq!(calc("(2+3)*4"), 20);
    assert_eq!(calc("10 - 2 - 3"), 5);
    assert_eq!(calc("123*2"), 246);
    assert_eq!(calc("7"), 7);
    println!("OK");
}
