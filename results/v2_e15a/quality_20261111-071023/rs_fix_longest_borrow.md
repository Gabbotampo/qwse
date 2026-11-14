```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().next().cloned().unwrap_or(String::new());
    for w in words {
        if w.len() > best.len() {
            best = w.clone();
        }
    }
    &best
}
```