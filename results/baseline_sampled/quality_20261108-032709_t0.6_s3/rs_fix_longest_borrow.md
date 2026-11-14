```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = std::ptr::NonNull::dangling();
    for w in words {
        if w.len() > best.map(|p| unsafe { p.as_ptr().cast::<usize>() }).unwrap_or(0) {
            best = std::ptr::NonNull::new(w.as_ptr()).unwrap();
        }
    }
    unsafe { best.as_ptr().cast::<str>() }
}
```