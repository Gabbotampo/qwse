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
                let lower = current_word.to_lowercase();
                *freq.entry(lower).or_insert(0) += 1;
                current_word.clear();
                in_word = false;
            }
        }
    }

    // Handle the last word if the text ends with an alphanumeric character
    if in_word {
        let lower = current_word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }

    // Convert to Vec and sort
    let mut result: Vec<_> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        // Sort by count descending, then by word ascending
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}
```