```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = 0;
    let mut best_word = "";
    for w in words {
        if w.len() > best {
            best = w.len();
            best_word = &w[..];
        }
    }
    best_word
}
```