```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().fold(("", std::ptr::null_mut()), |(len, best), word| {
        let word_len = word.len();
        if word_len > len {
            (word_len, word)
        } else if word_len == len {
            (word_len, std::cmp::max(best, word))
        } else {
            (len, best)
        }
    }).1;

    unsafe { std::mem::transmute(best) }
}
```