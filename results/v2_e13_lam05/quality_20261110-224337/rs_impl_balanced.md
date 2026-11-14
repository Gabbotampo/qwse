```rust
pub fn balanced(s: &str) -> bool {
    let mut stack = Vec::new();
    
    for c in s.chars() {
        match c {
            '(' | '[' | '{' => stack.push(c),
            ')' | ']' | '}' => {
                if stack.is_empty() {
                    return false;
                }
                let top = stack.pop().unwrap();
                if (top == '(' && c != ')') || (top == '[' && c != ']') || (top == '{' && c != '}') {
                    return false;
                }
            }
            _ => {}
        }
    }
    
    stack.is_empty()
}
```