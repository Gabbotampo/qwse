```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = std::collections::HashMap::new();
    let mut word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_alphanumeric() {
            word.push(c);
            in_word = true;
        } else {
            if in_word {
                in_word = false;
                let lower = word.to_lowercase();
                *freq.entry(lower).or_insert(0) += 1;
                word.clear();
            }
        }
    }

    // Handle the last word if the text ends with a word
    if in_word {
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<_> = freq.into_iter().map(|(k, v)| (k, v)).collect();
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