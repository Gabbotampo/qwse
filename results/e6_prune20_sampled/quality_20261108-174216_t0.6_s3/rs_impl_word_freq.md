```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|word| (word.to_lowercase(), 1))
        .fold(
            std::collections::HashMap::new(),
            |mut acc, (word, count)| {
                *acc.entry(word).or_insert(0) += count;
                acc
            },
        )
        .into_iter()
        .sorted_by(|a, b| {
            if a.1 != b.1 {
                b.1.cmp(&a.1)
            } else {
                a.0.cmp(&b.0)
            }
        })
        .map(|(word, count)| (word, count))
        .collect()
}
```