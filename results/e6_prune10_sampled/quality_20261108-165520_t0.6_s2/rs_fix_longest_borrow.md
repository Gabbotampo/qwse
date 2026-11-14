```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().fold(("", std::ptr::null_mut()), |(best_str, best_ptr), word| {
        if word.len() > best_str.len() {
            (word, std::ptr::addr_of!(word))
        } else {
            (best_str, best_ptr)
        }
    }).0;

    unsafe { &*best }
}
```