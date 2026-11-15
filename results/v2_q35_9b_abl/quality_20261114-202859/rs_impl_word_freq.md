```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words: Vec<(String, usize)> = Vec::new();
    let mut current_word: String = String::new();

    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            current_word.push(ch.to_ascii_lowercase());
        } else {
            if !current_word.is_empty() {
                let count = words.iter().rfind(|&x| x.0 == current_word).map(|x| x.1).unwrap_or(0);
                words.push((current_word.clone(), count + 1));
                current_word.clear();
            }
        }
    }

    if !current_word.is_empty() {
        let count = words.iter().rfind(|&x| x.0 == current_word).map(|x| x.1).unwrap_or(0);
        words.push((current_word, count + 1));
    }

    words.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });

    words
}
```