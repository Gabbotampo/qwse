```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = HashMap::new();

    for word in text.split_whitespace() {
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<_> = freq.into_iter()
        .map(|(k, v)| (k, v))
        .collect();

    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        if count_cmp == std::cmp::Ordering::Equal {
            a.0.cmp(&b.0)
        } else {
            count_cmp
        }
    });

    result
}
```