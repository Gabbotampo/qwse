mod solution;
use solution::balanced as b;
fn main() {
    assert!(b("") && b("([]{})") && b("a(b[c]{d}e)f"));
    assert!(!b("(]") && !b("(") && !b(")(") && !b("([)]"));
    println!("OK");
}
