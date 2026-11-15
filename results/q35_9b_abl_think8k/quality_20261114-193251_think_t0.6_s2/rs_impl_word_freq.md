<think>

</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words: Vec<(String, usize)> = Vec::new();
    
    let mut current_word = String::new();
    let mut current_count = 0;
    
    for byte in text.bytes() {
        if byte.is_ascii_alphanumeric() {
            let lower = byte.to_ascii_lowercase();
            if current_word.is_empty() {
                current_word.push(lower);
            } else {
                current_word.push(lower);
            }
        } else {
            if !current_word.is_empty() {
                let word = current_word.clone();
                let count = current_count;
                current_word.clear();
                current_count = 0;
                
                // Check if this word already exists
                let mut found = false;
                for i in 0..words.len() {
                    if words[i].0 == word {
                        words[i].1 += count;
                        found = true;
                        break;
                    }
                }
                
                if !found {
                    words.push((word, count));
                }
            }
        }
    }
    
    // Handle the last word if the string doesn't end with a separator
    if !current_word.is_empty() {
        let word = current_word.clone();
        let count = current_count;
        
        let mut found = false;
        for i in 0..words.len() {
            if words[i].0 == word {
                words[i].1 += count;
                found = true;
                break;
            }
        }
        
        if !found {
            words.push((word, count));
        }
    }
    
    // Sort by count descending, then by word ascending
    words.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    
    words
}
```