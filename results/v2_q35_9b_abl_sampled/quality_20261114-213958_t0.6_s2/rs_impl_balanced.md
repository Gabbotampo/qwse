```rust
pub fn balanced(s: &str) -> bool {
    let mut stack = Vec::new();
    let mut chars = s.chars().peekable();
    
    while let Some(ch) = chars.next() {
        if ch == '(' || ch == '[' || ch == '{' {
            stack.push(ch);
        } else if ch == ')' || ch == ']' || ch == '}' {
            if stack.is_empty() {
                return false;
            }
            let top = stack.pop().unwrap();
            if (top == '(' && ch != ')') ||
               (top == '[' && ch != ']') ||
               (top == '{' && ch != '}') {
                return false;
            }
        }
    }
    
    stack.is_empty()
}
```