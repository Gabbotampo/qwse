```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = &String::new();
    for w in words {
        if w.len() > best.len() {
            best = w;
        }
    }
    best
}
```