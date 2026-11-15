```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut counts: HashMap<String, usize> = HashMap::new();

    let mut current_word = String::new();
    let mut flush_word = |word: &mut String| {
        if !word.is_empty() {
            let count = counts.entry(word.clone()).or_insert(0);
            *count += 1;
            word.clear();
        }
    };

    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            current_word.push(ch.to_ascii_lowercase());
        } else {
            flush_word(&mut current_word);
        }
    }
    flush_word(&mut current_word);

    let mut result: Vec<(String, usize)> = counts.into_iter().collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    result
}
```