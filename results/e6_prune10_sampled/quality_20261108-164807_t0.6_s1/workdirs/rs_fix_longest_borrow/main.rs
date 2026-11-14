mod solution;
use solution::longest;
fn main() {
    let v: Vec<String> = ["ab", "abcd", "xyzw", "a"].iter().map(|s| s.to_string()).collect();
    assert_eq!(longest(&v), "abcd");
    let e: Vec<String> = vec![];
    assert_eq!(longest(&e), "");
    let one = vec![String::from("solo")];
    assert_eq!(longest(&one), "solo");
    println!("OK");
}
