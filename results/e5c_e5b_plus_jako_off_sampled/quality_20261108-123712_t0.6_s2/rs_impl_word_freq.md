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
        } else if in_word {
            in_word = false;
            let lower_word = current_word.to_lowercase();
            *freq.entry(lower_word).or_insert(0) += 1;
            current_word.clear();
        }
    }

    // Handle the last word if the text ends with an alphanumeric character
    if in_word {
        let lower_word = current_word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    // Convert HashMap to Vec of (String, usize)
    let mut result: Vec<_> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    // Sort by count descending, then word ascending
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}
```