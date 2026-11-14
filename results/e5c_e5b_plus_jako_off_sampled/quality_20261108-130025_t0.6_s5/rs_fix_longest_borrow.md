```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().position(|w| w.len() == words[0].len()).unwrap_or(0);
    for i in 1..words.len() {
        if words[i].len() > words[best].len() {
            best = i;
        }
    }
    &words[best][..]
}
```