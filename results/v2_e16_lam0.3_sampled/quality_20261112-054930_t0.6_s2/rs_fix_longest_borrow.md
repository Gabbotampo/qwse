```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    words.iter().fold("", |best, w| if w.len() > best.len() { w } else { best })
}
```