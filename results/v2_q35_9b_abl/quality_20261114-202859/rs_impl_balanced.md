```rust
pub fn balanced(s: &str) -> bool {
    let mut stack: Vec<char> = Vec::new();
    let pairs = [('(', ')', 0), ('[', ']', 0), ('{', '}', 0)];

    for c in s.chars() {
        if c == '(' || c == '[' || c == '{' {
            stack.push(c);
        } else if c == ')' || c == ']' || c == '}' {
            if stack.is_empty() {
                return false;
            }
            let top = stack.pop().unwrap();
            if !pairs.iter().any(|(open, close, _)| open == top && *close == c) {
                return false;
            }
        }
    }
    stack.is_empty()
}
```