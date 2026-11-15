<think>

</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    if text.is_empty() {
        return Vec::new();
    }

    let mut words: Vec<String> = Vec::new();
    let mut current = String::new();

    for c in text.chars() {
        if c.is_ascii_alphanumeric() {
            current.push(c.to_ascii_lowercase());
        } else if !current.is_empty() {
            words.push(current);
            current.clear();
        }
    }

    if !current.is_empty() {
        words.push(current);
    }

    if words.is_empty() {
        return Vec::new();
    }

    let mut freq: std::collections::HashMap<String, usize> = std::collections::HashMap::new();
    for word in words {
        *freq.entry(word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().collect();
    result.sort_by(|a, b| {
        if b.1 != a.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });

    result
}
```