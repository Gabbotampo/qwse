```rust
pub fn balanced(s: &str) -> bool {
    let mut stack = Vec::new();
    let brackets: [(&str, &str); 3] = [("(", ")"), ("[", "]"), ("{", "}")];

    for c in s.chars() {
        if let Some((&open, &close)) = brackets.iter().find(|&&(o, _)| o == c) {
            stack.push(c);
            continue;
        }

        if let Some(top) = stack.last() {
            if let Some((&open, &close)) = brackets.iter().find(|&&(o, c)| o == *top && c == c) {
                stack.pop();
                continue;
            }
        }

        return false;
    }

    stack.is_empty()
}
```