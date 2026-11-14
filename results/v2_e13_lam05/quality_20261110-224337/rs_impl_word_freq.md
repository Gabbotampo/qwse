```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut freq_map = HashMap::new();
    
    let mut current_word = String::new();
    let mut in_word = false;
    
    for c in text.chars() {
        if c.is_alphanumeric() {
            if !in_word {
                in_word = true;
                current_word.push(c);
            } else {
                current_word.push(c);
            }
        } else {
            if in_word {
                in_word = false;
                let lower_word = current_word.to_lowercase();
                *freq_map.entry(lower_word).or_insert(0) += 1;
                current_word.clear();
            }
        }
    }
    
    // Handle the case where the text ends with a word
    if in_word {
        let lower_word = current_word.to_lowercase();
        *freq_map.entry(lower_word).or_insert(0) += 1;
    }
    
    // Convert to vector and sort by count descending, then by word ascending
    let mut result: Vec<(String, usize)> = freq_map.into_iter().map(|(k, v)| (k, v)).collect();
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