```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    use std::cmp::Ordering;

    let mut counts: HashMap<String, usize> = HashMap::new();

    let mut start: Option<usize> = None;
    let bytes = text.as_bytes();
    let len = bytes.len();

    let mut i = 0;
    while i < len {
        if bytes[i].is_ascii_alphanumeric() {
            if start.is_none() {
                start = Some(i);
            }
        } else {
            if let Some(s) = start {
                let word = &text[s..i];
                *counts.entry(word.to_lowercase()).or_insert(0) += 1;
                start = None;
            }
        }
        i += 1;
    }

    if let Some(s) = start {
        let word = &text[s..len];
        *counts.entry(word.to_lowercase()).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = counts.into_iter().collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    result
}
```