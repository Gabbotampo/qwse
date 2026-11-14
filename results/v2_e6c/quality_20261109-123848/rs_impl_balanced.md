```rust
pub fn balanced(s: &str) -> bool {
    let mut stack = Vec::new();
    for c in s.chars() {
        match c {
            '(' | '[' | '{' => stack.push(c),
            ')' => match stack.pop() {
                Some('(') => continue,
                _ => return false,
            },
            ']' => match stack.pop() {
                Some('[') => continue,
                _ => return false,
            },
            '}' => match stack.pop() {
                Some('{') => continue,
                _ => return false,
            },
            _ => {}
        }
    }
    stack.is_empty()
}
```