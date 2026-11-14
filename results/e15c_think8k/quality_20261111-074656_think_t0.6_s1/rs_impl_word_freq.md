<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of tuples with (word, count) sorted by count descending and then word ascending. Let me think about how to approach this.

First, I have to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So any non-alphanumeric character is a separator. So I need to split the text into words based on those separators.

How to split the text? Maybe using split_whitespace? Wait, no, because split_whitespace splits on any whitespace, but the problem says that anything else separates words. So maybe split on any non-alphanumeric character. So perhaps using split with a regex? But the problem says to use only the standard library. Oh right, so no regex. Hmm.

Alternative approach: iterate through the characters and collect the alphanumeric sequences. So, I can loop through each character in the text, and whenever I encounter an alphanumeric character, start collecting until I hit a non-alphanumeric. Then, each such sequence is a word.

So, let's think about that. I can have a vector to hold the words. Then, for each character in text, check if it's alphanumeric. If it is, add to current word. If not, then if current word is not empty, add it to the vector and reset current word. Also, after the loop ends, check if there's a remaining word to add.

Yes, that's a way to split the text into words. So that's the first step.

Once I have all the words, I need to count their frequencies. But the words are case-insensitive, and the result should be in lowercase. So, for each word, convert it to lowercase, then count.

So, for example, if the input is "Hello hello", the words would be "Hello" and "hello", which both convert to "hello" and count as 2.

So, I can create a HashMap where the key is the lowercase word, and the value is the count. Then, iterate over the words, convert each to lowercase, and update the counts.

Once the counts are done, I need to collect the (word, count) pairs into a vector, then sort them. The sort needs to be first by count descending, then by word ascending.

So, the steps are:

1. Split the text into words as described.
2. Convert each word to lowercase and count frequencies.
3. Collect the counts into a vector.
4. Sort the vector according to the specified criteria.

Now, let's think about implementing each step.

For splitting into words:

Initialize a vector to hold the words. Let's have a variable current_word as a String. Iterate over each character in text:

for c in text.chars() {
    if c.is_ascii_alphanumeric() {
        current_word.push(c);
    } else {
        if !current_word.is_empty() {
            words.push(current_word);
            current_word = String::new();
        }
    }
}
After the loop ends, check if current_word is not empty and add it to words.

Yes, that should collect all the words.

Then, process each word. Let's create a HashMap, maybe using std::collections::HashMap.

But since we need to collect into a vector, perhaps we can use a HashMap to count, then collect into a vector.

So:

let mut counts = HashMap::new();
for word in words {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Then, collect the entries into a vector of (String, usize) pairs.

let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();

Then sort the result. The sort needs to be first by count descending, then by word ascending.

In Rust, we can sort with a custom comparator. So, for the vector, we can sort with:

result.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Wait, because we want descending order for the count. So when comparing a and b, if b's count is higher than a's, then it comes first. So the sort order is: first compare counts in reverse, and if equal, compare the words in ascending order.

Yes, that's correct.

So putting it all together.

Now, putting all these steps into the function.

But let's make sure about the steps:

- Split the text into words.
- Convert each to lowercase, count.
- Collect into vector.
- Sort.

Now, code:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words = Vec::new();
    let mut current_word = String::new();
    for c in text.chars() {
        if c.is_ascii_alphanumeric() {
            current_word.push(c);
        } else {
            if !current_word.is_empty() {
                words.push(current_word);
                current_word = String::new();
            }
        }
    }
    // After loop, check if there's remaining word
    if !current_word.is_empty() {
        words.push(current_word);
    }

    let mut counts = std::collections::HashMap::new();
    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });
    result
}

Wait, but the words are collected as Strings. So the words vector is a Vec<String>, then each word is converted to lowercase. That's correct.

Testing some cases. For example, if text is "Hello, world! Hello.", the words would be ["Hello", "world", "Hello"], then counts would be "hello" -> 2, "world" -> 1. The result would be [("hello", 2), ("world", 1)].

Another example: "a a a b". The words are ["a", "a", "a", "b"], counts: a:3, b:1. Sorted as [("a",3), ("b",1)].

Another case: "A a". The words are ["A", "a"], counts: "a" -> 2. So the result is [("a", 2)].

What about words with mixed cases, like "Apple apple"? The counts would be "apple" -> 2.

So the code seems correct.

Now, the code uses HashMap, which is part of the standard library. So that's allowed.

The function returns the sorted vector.

Yes, that should work.

Now, check for edge cases. For example, empty text: returns empty vector. Text with all non-alphanumeric characters: returns empty. Text with one word, etc.

Another thing: the split on non-alphanumeric. For example, "abc123" is one word. "abc,123" is split into "abc" and "123".

Yes, that's correct.

So the code should be correct.

Now, write the code as a single fenced code block.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words = Vec::new();
    let mut current_word = String::new();
    for c in text.chars() {
        if c.is_ascii_alphanumeric() {
            current_word.push(c);
        } else {
            if !current_word.is_empty() {
                words.push(current_word);
                current_word = String::new();
            }
        }
    }
    if !current_word.is_empty() {
        words.push(current_word);
    }

    let mut counts = HashMap::new();
    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });
    result
}
```