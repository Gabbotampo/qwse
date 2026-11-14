use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|(word, count)| (-count, word));
    freq
}
