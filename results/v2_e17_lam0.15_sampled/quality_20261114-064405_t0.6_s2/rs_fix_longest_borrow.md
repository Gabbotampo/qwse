```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = 0;
    let mut best_str = "";
    for w in words {
        if w.len() > best {
            best = w.len();
            best_str = w;
        }
    }
    best_str
}
```