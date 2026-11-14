```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().next();
    for w in words {
        if w.len() > best.unwrap().len() {
            best = Some(w);
        }
    }
    best.unwrap_or(&String::new()[0..0])
}
```