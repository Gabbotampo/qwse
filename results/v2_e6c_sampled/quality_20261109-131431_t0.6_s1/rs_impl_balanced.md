```rust
pub fn balanced(s: &str) -> bool {
    let mut stack = Vec::new();
    let mut i = 0;
    while i < s.len() {
        let c = s.as_bytes()[i];
        match c {
            b'(' | b'[' | b'{' => {
                stack.push(c);
                i += 1;
            }
            b')' | b']' | b'}' => {
                if stack.is_empty() {
                    return false;
                }
                let top = stack.pop().unwrap();
                if (top == b'(' && c == b')') ||
                   (top == b'[' && c == b']') ||
                   (top == b'{' && c == b'}') {
                    i += 1;
                } else {
                    return false;
                }
            }
            _ => {
                i += 1;
            }
        }
    }
    stack.is_empty()
}
```