```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = std::collections::HashMap::new();

    for word in text.split(|c: char| !c.is_alphanumeric()) {
        if !word.is_empty() {
            let lower = word.to_lowercase();
            *counts.entry(lower).or_insert(0) += 1;
        }
    }

    let mut result: Vec<(String, usize)> = counts.into_iter().collect();
    result.sort_by(|a, b| {
        // Sort by count descending, then by word ascending
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    result
}
```