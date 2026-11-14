```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut freq = HashMap::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_ascii_alphanumeric() {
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

    // Handle the last word if text ends with alphanumeric
    if in_word {
        let lower_word = current_word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    // Convert HashMap to Vec and sort
    let mut result: Vec<_> = freq.into_iter().collect();
    result.sort_by(|a, b| {
        // Primary sort: count descending
        b.1.cmp(&a.1)
            // Secondary sort: word ascending
            .then_with(|| a.0.cmp(&b.0))
    });

    result
}
```