```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = std::collections::HashMap::new();

    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_alphanumeric() {
            current_word.push(c);
            in_word = true;
        } else {
            if in_word {
                let lower_word = current_word.to_lowercase();
                *freq.entry(lower_word).or_insert(0) += 1;
                current_word.clear();
                in_word = false;
            }
        }
    }

    // Handle the last word if the text ends with alphanumeric
    if in_word {
        let lower_word = current_word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let cmp = b.1.cmp(&a.1);
        if cmp == std::cmp::Ordering::Equal {
            a.0.cmp(&b.0)
        } else {
            cmp
        }
    });

    result
}
```