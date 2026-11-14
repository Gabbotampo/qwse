mod solution;
use solution::word_freq;
fn p(v: &[(&str, usize)]) -> Vec<(String, usize)> { v.iter().map(|(w, c)| (w.to_string(), *c)).collect() }
fn main() {
    assert_eq!(word_freq("The cat, the DOG; the end. Cat!"), p(&[("the", 3), ("cat", 2), ("dog", 1), ("end", 1)]));
    assert_eq!(word_freq(""), p(&[]));
    assert_eq!(word_freq("a1 A1 b-b"), p(&[("a1", 2), ("b", 2)]));
    assert_eq!(word_freq("zeta alpha"), p(&[("alpha", 1), ("zeta", 1)]));
    println!("OK");
}
