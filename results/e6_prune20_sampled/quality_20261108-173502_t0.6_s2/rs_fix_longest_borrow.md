```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = words.iter().fold(("", std::ptr::null_mut()), |(len, best), w| {
        if w.len() > len {
            (w.len(), std::mem::replace(best, std::ptr::null_mut()))
        } else if w.len() == len {
            (len, std::mem::replace(best, std::ptr::null_mut()))
        } else {
            (len, best)
        }
    }).0;

    unsafe { std::ptr::as_mut_ptr(best) }
}
```