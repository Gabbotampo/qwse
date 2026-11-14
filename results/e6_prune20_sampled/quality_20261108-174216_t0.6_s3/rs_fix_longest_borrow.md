```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().fold(("", 0), |(best_word, _), word| {
        if word.len() > best_word.len() {
            (word, word.len())
        } else {
            (best_word, best_word.len())
        }
    }).0;

    best
}
```