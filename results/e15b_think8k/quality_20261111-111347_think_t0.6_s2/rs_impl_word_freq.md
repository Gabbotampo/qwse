<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are (word, count), sorted by count descending and then word ascending. Words are considered case-insensitively, and returned in lowercase. And I have to use only the standard library, no main function.

First, I need to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So any non-alphanumeric character is a separator. So I need to split the text on any non-alphanumeric character.

How to split the text? Maybe using split_whitespace? No, because split_whitespace splits on any whitespace, but the problem says any non-alphanumeric separates words. So maybe using split with a custom predicate.

Alternatively, use regex. But the problem says to use only the standard library. So regex is allowed? Well, the standard library has regex in the std::str::Split, but maybe I can use split with a closure.

Wait, the split method can take a closure as a predicate. For example, text.split(|c: char| !c.is_alphanumeric()). But that would split on any character that is not alphanumeric. So that would split the text into words, each being a sequence of alnum chars.

Yes. So first, split the text into words using split(|c: char| !c.is_alphanumeric()).

But then, each word is a string slice. Then, for each word, we need to convert it to lowercase, and count the occurrences.

So steps:

1. Split the text into words, using split on non-alphanumeric characters.

2. For each word, convert to lowercase.

3. Count the frequency of each lowercase word.

4. Sort the frequency map by count descending, then word ascending.

So, how to implement this.

First, split the text into words. Let's see:

let words: Vec<&str> = text.split(|c: char| !c.is_alphanumeric()).collect();

But then, for each word in words, we need to process it. However, the split method will split on any non-alphanumeric, so consecutive non-alphanumeric will result in empty strings. For example, "a,,b" would split into ["a", "", "b"], so we need to filter out empty strings.

So, after splitting, we can filter out empty strings.

So:

let words: Vec<&str> = text.split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .collect();

Then, for each word in words, convert to lowercase. For example, "Hello" becomes "hello".

Then, count the frequencies. We can use a HashMap for this. The key is the lowercase word, the value is the count.

So:

use std::collections::HashMap;

let mut freq = HashMap::new();

for word in &words {
    let lower = word.to_lowercase();
    *freq.entry(lower).or_insert(0) += 1;
}

Then, collect the entries into a vector of (String, usize) pairs.

let mut vec: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

Then, sort the vector. The sort needs to be first by count descending, then by word ascending.

So, we can sort the vector with a custom comparator.

vec.sort_by(|a, b| {
    // compare counts first
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Wait, because we want descending order for count. So if a has higher count than b, it should come first. So for b.1.cmp(&a.1) gives reverse order.

Alternatively, sort with a closure that first compares the counts in reverse, and then the words in normal order.

So the sort_by closure would be:

vec.sort_by(|a, b| {
    // compare counts descending
    b.1.cmp(&a.1)
        // if equal, compare words ascending
        .then_with(|| a.0.cmp(&b.0))
});

Wait, the then_with is for when the first comparison is equal. So, for example, if counts are equal, then compare the words.

So, the sort is done with a closure that first compares the counts in reverse (so higher counts come first), and if equal, compare the words in ascending order.

Once sorted, return the vector.

Putting it all together.

Now, the function signature is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

So, in code:

use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .collect();
    
    let mut freq = HashMap::new();
    for word in &words {
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });
    result
}

Wait, but the result is a Vec of (String, usize). The keys in the HashMap are String, because we called to_lowercase() on the word, which returns a String.

Yes. So, the code should work.

Testing some cases:

For example, text "Hello hello, world!" should split into ["Hello", "hello", "world"].

Then, lowercased to "hello", "hello", "world".

Counts: hello: 2, world: 1.

Sorted by count descending, then word ascending: [("hello", 2), ("world", 1)].

Another example: text "A a A" would split into ["A", "a", "A"], lowercased to "a", "a", "a", count 3. So result is [("a", 3)].

Edge cases: empty text returns empty vec. Text with all non-alnum, like "!!!", returns empty vec.

Another case: text "a b c a" → counts a:2, b:1, c:1 → sorted by count descending, then word: [("a",2), ("b",1), ("c",1)].

Yes.

Now, the code uses only standard library. It uses HashMap, which is in std::collections. The split with closure is allowed. The to_lowercase() is a method on &str.

So, the code should be correct.

Now, write the code as a single fenced code block.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .collect();
    
    let mut freq = HashMap::new();
    for word in &words {
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });
    result
}
```