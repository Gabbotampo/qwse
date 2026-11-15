```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    
    let mut counts: HashMap<String, usize> = HashMap::new();
    
    let mut current_word = String::new();
    
    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            current_word.push(ch.to_ascii_lowercase());
        } else {
            if !current_word.is_empty() {
                *counts.entry(current_word.clone()).or_insert(0) += 1;
                current_word.clear();
            }
        }
    }
    
    if !current_word.is_empty() {
        *counts.entry(current_word).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = counts.into_iter().collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });
    
    result
}
```