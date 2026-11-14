```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = std::collections::HashMap::new();
    let mut words = Vec::new();
    let mut current_word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_ascii_alphanumeric() {
            current_word.push(c);
            in_word = true;
        } else if in_word {
            words.push(current_word.to_lowercase());
            current_word.clear();
            in_word = false;
        }
    }

    if in_word {
        words.push(current_word.to_lowercase());
    }

    for word in words {
        *freq.entry(word).or_insert(0) += 1;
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