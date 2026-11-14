```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().position(|w| w.len() == 0).map(|i| &words[i][..]).unwrap_or(&String::new()[..]);
    for (i, &w) in words.iter().enumerate() {
        if w.len() > best.len() {
            best = &w[..];
        }
    }
    best
}
```