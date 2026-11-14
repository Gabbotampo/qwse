use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .collect();
    
    let mut freq = HashMap::new();
    for word in &words {
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });
    result
}
