```rust
pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best = std::mem::MaybeUninit::uninit();
    let mut best_len = 0;
    for w in words {
        if w.len() > best_len {
            best = unsafe { std::mem::MaybeUninit::assume_init(w.clone()) };
            best_len = w.len();
        }
    }
    unsafe { &*best.as_ptr() }
}
```