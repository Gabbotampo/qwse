```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = std::ptr::NonNull::dangling();
    for w in words {
        if w.len() > unsafe { best.as_ref().unwrap().len() } {
            best = std::ptr::NonNull::new(w as *const String as *mut String).unwrap();
        }
    }
    unsafe { best.as_ref().unwrap() }
}
```