pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words: Vec<&str> = text.split(|c| !c.is_alphanumeric()).collect();
    let mut freq = HashMap::new();

    for word in words {
        if word.is_empty() {
            continue;
        }
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|(word, count)| (-count, word));

    result
}
