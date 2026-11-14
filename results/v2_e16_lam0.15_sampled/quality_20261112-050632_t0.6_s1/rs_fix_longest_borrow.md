```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = std::ptr::null();
    for w in words {
        if w.len() > unsafe { best.as_ref().unwrap_or(&String::new()).len() } {
            best = w.as_ptr();
        }
    }
    unsafe { &*best }
}
```