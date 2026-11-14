```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut freq = HashMap::new();
    let mut word = String::new();
    let mut in_word = false;

    for c in text.chars() {
        if c.is_alphanumeric() {
            if !in_word {
                in_word = true;
                word.clear();
            }
            word.push(c);
        } else {
            if in_word {
                in_word = false;
                let lower_word = word.to_lowercase();
                *freq.entry(lower_word).or_insert(0) += 1;
                word.clear();
            }
        }
    }

    // Handle the last word if the text ends with a word
    if in_word {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    // Convert HashMap to Vec and sort
    let mut result: Vec<_> = freq.into_iter().collect();
    result.sort_by(|a, b| {
        // Sort by count descending, then word ascending
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    result
}
```