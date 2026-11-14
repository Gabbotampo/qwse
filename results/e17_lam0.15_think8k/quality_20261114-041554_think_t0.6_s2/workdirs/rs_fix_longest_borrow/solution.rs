pub fn longest<'a>(words: &'a [String]) -> &'a str {
    if words.is_empty() {
        return &"";
    }
    let mut best = 0;
    for (i, w) in words.iter().enumerate() {
        if w.len() > words[best].len() {
            best = i;
        }
    }
    &words[best]
}
