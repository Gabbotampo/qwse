```rust
pub fn balanced(s: &str) -> bool {
    let mut stack: Vec<char> = Vec::new();
    let brackets: [(char, char); 3] = [('(', ')'), ('[', ']'), ('{', '}')];
    
    for c in s.chars() {
        if let Some((&open, &close)) = brackets.iter().find(|&&(o, _)| o == c) {
            stack.push(c);
            continue;
        }
        
        if let Some(top) = stack.last() {
            if let Some((&open, &close)) = brackets.iter().find(|&&(o, c)| o == *top && c == c) {
                if *top == c {
                    stack.pop();
                    continue;
                }
            }
        }
        
        return false;
    }
    
    stack.is_empty()
}
```