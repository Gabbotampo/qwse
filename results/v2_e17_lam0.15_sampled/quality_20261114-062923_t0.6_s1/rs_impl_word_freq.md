```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut freq = HashMap::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_alphanumeric() {
            if !in_word {
                in_word = true;
                current_word.clear();
            }
            current_word.push(c);
        } else if in_word {
            in_word = false;
            let lower_word = current_word.to_lowercase();
            *freq.entry(lower_word).or_insert(0) += 1;
            current_word.clear();
        }
    }

    // Handle the last word if the text ends with alphanumeric characters
    if in_word {
        let lower_word = current_word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    // Convert HashMap to Vec of (String, usize) and sort
    let mut result: Vec<_> = freq.into_iter().collect();
    result.sort_by(|a, b| {
        // Sort primarily by count descending
        b.1.cmp(&a.1)
            // Then by word ascending
            .then_with(|| a.0.cmp(&b.0))
    });

    result
}
```