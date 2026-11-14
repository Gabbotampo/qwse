pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut result: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|x| (-x.1, x.0));
    result
}
