```rust
pub fn balanced(s: &str) -> bool {
    let mut stack = Vec::new();
    let brackets = ['(', ')', '[', ']', '{', '}'];
    
    for c in s.chars() {
        if brackets.contains(&c) {
            if c == ')' && stack.last() == Some(&'(') {
                stack.pop();
                continue;
            }
            if c == ']' && stack.last() == Some(&'[') {
                stack.pop();
                continue;
            }
            if c == '}' && stack.last() == Some(&'{') {
                stack.pop();
                continue;
            }
            stack.push(c);
        }
    }
    
    stack.is_empty()
}
```