```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = 0;
    for (i, w) in words.iter().enumerate() {
        if w.len() > best {
            best = i;
        }
    }
    &words[best]
}
```