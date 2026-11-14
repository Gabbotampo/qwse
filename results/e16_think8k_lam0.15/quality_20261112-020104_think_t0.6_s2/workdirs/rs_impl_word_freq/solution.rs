pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    let words: Vec<String> = text.split(|c| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    for word in words {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|&(ref word, count)| (-count, word));
    freq
}
