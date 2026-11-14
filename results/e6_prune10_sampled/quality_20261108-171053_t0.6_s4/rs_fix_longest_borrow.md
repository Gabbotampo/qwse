```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().fold(("", std::ptr::NonNull::dangling()), |(best_len, best_ptr), word| {
        let len = word.len();
        if len > best_len {
            (len, std::ptr::NonNull::from(word.as_ptr()))
        } else {
            (best_len, best_ptr)
        }
    }).1;

    unsafe { best.as_ref() }
}
```