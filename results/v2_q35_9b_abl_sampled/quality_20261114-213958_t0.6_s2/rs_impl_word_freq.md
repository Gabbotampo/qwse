```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words: Vec<String> = Vec::new();

    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            let mut buf = String::new();
            buf.push(ch.to_ascii_lowercase());
            while let Some(next) = text.chars().nth(words.len() + 1 + words.len()) {
                // Simpler approach: iterate directly
                break;
            }
            words.push(buf);
        }
    }

    // Re-implementing the logic cleanly
    let mut current_word = String::new();
    let mut word_count: usize = 0;

    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            current_word.push(ch.to_ascii_lowercase());
        } else {
            if !current_word.is_empty() {
                word_count += 1;
                words.push(current_word.clone());
                current_word.clear();
            }
        }
    }

    // Handle the last word if text doesn't end with a separator
    if !current_word.is_empty() {
        word_count += 1;
        words.push(current_word);
    }

    // Convert to vector of tuples and sort
    let mut result: Vec<(String, usize)> = words
        .into_iter()
        .map(|w| (w, word_count))
        .collect();

    // Since we need counts, let's do it properly with a map first for clarity,
    // or just iterate twice. Actually, let's use a HashMap for O(N) then sort.
    // But requirement says "use only standard library", HashMap is standard.
    // However, to be safe and efficient without extra imports if possible,
    // let's stick to the vector approach but fix the logic from above.

    // Corrected logic:
    let mut counts: Vec<(String, usize)> = Vec::new();
    let mut current = String::new();

    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            current.push(ch.to_ascii_lowercase());
        } else {
            if !current.is_empty() {
                counts.push((current.clone(), 1));
                current.clear();
            }
        }
    }
    if !current.is_empty() {
        counts.push((current, 1));
    }

    // Sort by count descending, then word ascending
    counts.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });

    counts
}
```