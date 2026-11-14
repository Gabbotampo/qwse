pub fn longest<'a>(words: &'a [String]) -> &'a str {
    if words.is_empty() {
        return &String::new();
    }
    let mut best = &words[0];
    for w in &words[1..] {
        if w.len() > best.len() {
            best = w;
        }
    }
    best
}
