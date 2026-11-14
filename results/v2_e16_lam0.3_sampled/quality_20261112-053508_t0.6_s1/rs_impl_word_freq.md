```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq_map = HashMap::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_alphanumeric() {
            current_word.push(c.to_ascii_lowercase());
            in_word = true;
        } else {
            if in_word {
                *freq_map.entry(current_word.clone()).or_insert(0) += 1;
                current_word.clear();
                in_word = false;
            }
        }
    }

    // Handle the last word if the text ends with alphanumeric characters
    if in_word {
        *freq_map.entry(current_word.clone()).or_insert(0) += 1;
    }

    let mut result: Vec<_> = freq_map.into_iter().collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        if count_cmp != std::cmp::Ordering::Equal {
            count_cmp
        } else {
            a.0.cmp(&b.0)
        }
    });

    result
}
```