```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = std::mem::MaybeUninit::uninit();
    let mut best_len = 0;
    for w in words {
        if w.len() > best_len {
            best = std::mem::MaybeUninit::new(w);
            best_len = w.len();
        }
    }
    unsafe { best.assume_init().as_str() }
}
```