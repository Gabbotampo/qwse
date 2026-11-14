```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = HashMap::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_alphanumeric() {
            current_word.push(c);
            in_word = true;
        } else {
            if in_word {
                if let Some(count) = freq.get_mut(&current_word.to_lowercase()) {
                    *count += 1;
                } else {
                    freq.insert(current_word.to_lowercase(), 1);
                }
                current_word.clear();
                in_word = false;
            }
        }
    }

    // Handle the last word if the text ends with an alphanumeric character
    if in_word {
        if let Some(count) = freq.get_mut(&current_word.to_lowercase()) {
            *count += 1;
        } else {
            freq.insert(current_word.to_lowercase(), 1);
        }
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().collect();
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