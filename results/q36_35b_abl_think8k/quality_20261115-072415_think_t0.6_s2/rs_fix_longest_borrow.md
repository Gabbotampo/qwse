

```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best: &str = "";
    for w in words {
        if w.len() > best.len() {
            best = w.as_str();
        }
    }
    best
}
```