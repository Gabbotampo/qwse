```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = unsafe { std::mem::replace(&mut words[0], String::new()) };
    for w in words {
        if w.len() > best.len() {
            best = std::mem::replace(&mut best, String::new());
        }
    }
    &best
}
```