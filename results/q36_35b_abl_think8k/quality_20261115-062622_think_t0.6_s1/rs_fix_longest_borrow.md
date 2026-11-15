

```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best: Option<&'a str> = None;
    for w in words {
        if best.map_or(true, |b| w.len() > b.len()) {
            best = Some(w.as_str());
        }
    }
    best.unwrap_or("")
}
```