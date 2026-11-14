use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text.split(|c: char| !c.is_alphanumeric()) {
        if word.is_empty() {
            continue;
        }
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}
