pub fn longest<'a>(words: &'a [String]) -> &'a str {
    if words.is_empty() {
        return "";
    }
    let mut best_index = 0;
    for (i, word) in words.iter().enumerate() {
        if word.len() > words[best_index].len() {
            best_index = i;
        }
    }
    &words[best_index]
}
