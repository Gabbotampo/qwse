```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut freq_map = HashMap::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_ascii_alphanumeric() {
            current_word.push(c);
            in_word = true;
        } else {
            if in_word {
                let lower_word = current_word.to_lowercase();
                *freq_map.entry(lower_word.clone()).or_insert(0) += 1;
                current_word.clear();
                in_word = false;
            }
        }
    }

    // Process the last word if any
    if in_word {
        let lower_word = current_word.to_lowercase();
        *freq_map.entry(lower_word.clone()).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq_map.into_iter().collect();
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