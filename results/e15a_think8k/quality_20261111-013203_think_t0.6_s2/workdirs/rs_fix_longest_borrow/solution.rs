pub fn longest<'a>(words: &'a [String]) -> &'a str {
    let mut best_index = 0;
    for (i, w) in words.iter().enumerate() {
        if w.len() > words[best_index].len() {
            best_index = i;
        }
    }
    if words.is_empty() {
        &String::new()
    } else {
        &words[best_index]
    }
}
