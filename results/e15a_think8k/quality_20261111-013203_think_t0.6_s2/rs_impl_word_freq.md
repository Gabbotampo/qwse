<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. Words are considered case-insensitively, and they should be in lowercase.

First, I need to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So anything that's not alphanumeric separates words. So I need to split the text on non-alphanumeric characters.

How to split the text into words? Maybe using regex? But the problem says to use only the standard library. So no regex. So I need to split the text into words by iterating through each character and grouping alphanumerics.

So, I can iterate over the text, collect characters into a word when they are alphanumeric, and split when a non-alphanumeric is found.

So steps:

1. Split the text into words, considering each sequence of alphanumerics as a word.

2. Convert each word to lowercase.

3. Count the frequency of each word.

4. Sort the counts: first by count descending, then by word ascending.

So, first, how to split into words.

Let me think about the process. For each character in the text, check if it's alphanumeric. When we encounter a non-alphanumeric, we end the current word (if any) and start a new word when the next character is alphanumeric.

So, I can loop through each character, and collect the words.

Let me think about code structure.

Initialize a vector to hold the words. Also, a current word buffer.

Loop through each character in text:

- if the character is alphanumeric, add to current word.
- else, if current word is not empty, add to the words vector, then reset current word.
- after loop ends, check if current word is not empty and add it.

Once the words are collected, process them.

Then, for each word, convert to lowercase.

Then, count frequencies. Use a HashMap to count.

Once the counts are done, collect the items into a vector, sort them.

Sorting: first by count descending, then by word ascending.

So, for the sorting, we can use the sort_by function with a custom comparator.

Now, implement each step.

Let's start with splitting into words.

In Rust, for a string slice, we can iterate over chars.

So:

let mut words = Vec::new();
let mut current_word = String::new();

for c in text.chars() {
    if c.is_alphanumeric() {
        current_word.push(c);
    } else {
        if !current_word.is_empty() {
            words.push(current_word);
            current_word = String::new();
        }
    }
}
// After loop, check if current_word is not empty
if !current_word.is_empty() {
    words.push(current_word);
}

That should collect all the words.

Once we have the words, convert each to lowercase.

So, for each word in words, we can create a lowercase version.

Then, count frequencies.

Use a HashMap<String, usize>:

let mut freq = std::collections::HashMap::new();

for word in words {
    let lower_word = word.to_lowercase();
    *freq.entry(lower_word).or_insert(0) += 1;
}

Then, collect the items into a vector of (String, usize).

let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

Then sort the result.

Sorting by count descending, then word ascending.

So, result.sort_by(|a, b| {
    // compare counts first
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Wait, because we want descending count. So for two elements a and b, if a's count is less than b's, then a comes after b. So when sorting, we can compare b.1 and a.1.

So, the sort_by closure would be:

result.sort_by(|a, b| {
    // compare counts in reverse order
    b.1.cmp(&a.1)
        .then_with(|| a.0.cmp(&b.0))
});

Wait, the .then_with is for when the first comparison is equal. So, if counts are equal, then compare the words in ascending order.

So, the sort_by closure can be written as:

result.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Or, using the then_with:

result.sort_by(|a, b| {
    b.1.cmp(&a.1)
        .then_with(|| a.0.cmp(&b.0))
});

Which is more concise.

So, in code:

result.sort_by(|a, b| {
    b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
});

Now, putting it all together.

Now, the function:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words = Vec::new();
    let mut current_word = String::new();
    
    for c in text.chars() {
        if c.is_alphanumeric() {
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
    
    let mut freq = std::collections::HashMap::new();
    for word in words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });
    
    result
}

Wait, but the words are collected as Strings, then converted to lowercase. So the key in the HashMap is lowercase, and the value is the count.

Then, the result is a vector of (String, usize), which is the lowercase word and count.

Yes.

Now, test cases.

For example, text "Hello, hello! 123" should split into ["Hello", "hello", "123"], converted to lowercase: "hello", "hello", "123". The counts are hello: 2, 123:1. Sorted by count descending, then word ascending. So the result would be [("123", 1), ("hello", 2)]? No, wait, the count for hello is 2, which is higher than 1. So the first entry is ("hello", 2), then ("123", 1).

Wait, the sort is by count descending. So the first entry is the highest count. So for the example, the result would be [("hello", 2), ("123", 1)].

Yes.

Another test case: text "a a a b b c" → words are ["a", "a", "a", "b", "b", "c"], converted to lowercase. counts: a:3, b:2, c:1. sorted by count descending, then word ascending. So the result is [("a",3), ("b",2), ("c",1)].

Yes.

Now, what about words with different cases? Like "Apple apple APPLE" → all converted to "apple", count 3.

So the code should handle that.

Now, the code uses the standard library. The HashMap is from std::collections.

So the code should be correct.

Now, check for edge cases. Empty text: returns empty vector. Text with all non-alphanumeric: returns empty. Text with one word: returns one entry.

Another case: text with multiple words separated by non-alphanumeric, like "word1-word2" → split into ["word1", "word2"], both lowercase.

Yes.

Now, code is written. The function is pub fn word_freq(...), returns Vec of tuples.

So the code should be correct.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words = Vec::new();
    let mut current_word = String::new();
    
    for c in text.chars() {
        if c.is_alphanumeric() {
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
    
    let mut freq = HashMap::new();
    for word in words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });
    
    result
}
```