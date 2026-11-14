```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = HashMap::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_alphanumeric() {
            if !in_word {
                in_word = true;
                current_word = c.to_lowercase().to_string();
            } else {
                current_word.push(c.to_lowercase().to_string()[0]);
            }
        } else {
            if in_word {
                in_word = false;
                *freq.entry(current_word.clone()).or_insert(0) += 1;
                current_word.clear();
            }
        }
    }

    if in_word {
        *freq.entry(current_word.clone()).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}
```