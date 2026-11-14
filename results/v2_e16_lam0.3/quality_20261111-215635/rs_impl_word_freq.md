```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = std::collections::HashMap::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_ascii_alphanumeric() {
            if !in_word {
                in_word = true;
                current_word.clear();
            }
            current_word.push(c.to_ascii_lowercase());
        } else if in_word {
            in_word = false;
            *freq.entry(current_word.clone()).or_insert(0) += 1;
            current_word.clear();
        }
    }

    if in_word {
        *freq.entry(current_word.clone()).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().collect();
    result.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });

    result
}
```