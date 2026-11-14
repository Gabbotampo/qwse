```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().fold(("", std::ptr::NonNull::new(0)), |(len, best), w| {
        let len = w.len();
        if len > len {
            (len, std::ptr::NonNull::from(w.as_ptr()))
        } else {
            (len, best)
        }
    }).1;

    unsafe { &*best.as_ptr() }
}
```