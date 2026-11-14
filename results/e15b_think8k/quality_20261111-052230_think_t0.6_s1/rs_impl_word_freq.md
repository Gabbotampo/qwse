<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are (word, count), sorted by count descending and then word ascending. Words are alphanumeric, separated by non-alphanumeric characters. Also, words are case-insensitive and returned in lowercase.

First, I need to split the text into words. How to split on non-alphanumeric characters? Well, the standard library has methods for this. Maybe using split_whitespace? No, because split_whitespace splits on any whitespace, but the problem says that any non-alphanumeric separates words. So maybe I need to split on regex, but the problem says to use only standard library. Oh right, so I can't use regex. So how to split the text into words?

Alternative approach: iterate through each character, collect characters into a word when they are alphanumeric, and split when a non-alphanumeric is found. So, I can loop through each character, and whenever I encounter a non-alphanumeric, I split the current word (if any) and start a new word.

So, the plan is:

1. Iterate over the text, collect characters into a word buffer when they are alphanumeric.
2. When a non-alphanumeric is found, add the current word (if any) to a list of words, then reset the buffer.
3. After the loop ends, check if there's a remaining word to add.
4. Once all words are collected, process them:
   a. Convert each word to lowercase.
   b. Count the frequency of each word.
5. Sort the frequency map by count descending, then word ascending.

Now, for the implementation steps.

First, collect the words. Let's create a Vec<String> for words.

For the iteration:

Initialize a buffer (current_word) as a String. Then for each c in text.chars():

if c is alphanumeric (c.is_alphanumeric()), then append to current_word.

else:

if current_word is not empty, add to words, reset current_word.

After the loop, check if current_word is not empty, add to words.

Once words are collected, we need to count frequencies. So, use a HashMap<String, usize> to count.

For each word in words:

convert to lowercase (word.to_lowercase()), then insert into the map.

Once counts are done, collect the items into a Vec<(String, usize)>, then sort them.

Sorting: first by count in descending order, then by word in ascending order.

In Rust, the sort can be done with a custom comparator. For the Vec, we can sort with a closure.

So, for the sorting step:

vec.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
});

That way, if counts are equal, compare the words lex order.

Now, putting it all together.

Implementing the word collection:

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

Then, process the words into a frequency map.

use std::collections::HashMap;

let mut freq = HashMap::new();
for word in words {
    let lower = word.to_lowercase();
    *freq.entry(lower).or_insert(0) += 1;
}

Then, collect into a vector:

let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

Sort the result.

result.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
});

Then return result.

Now, putting all this into the function.

But the function is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

So, code:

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
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}

Wait, but the words are pushed as String, and then converted to lowercase. So the keys in the HashMap are lowercase, and the words are stored as lowercase.

Yes, that's correct.

Testing some cases:

For example, text "Hello, world! Hello." should split into ["Hello", "world", "Hello"], then lower to "hello", "world", "hello". The counts are hello:2, world:1. Sorted by count descending, then word ascending: ("hello", 2), ("world", 1).

Another case: "a a a b b c" should have a:3, b:2, c:1. Sorted as a, b, c.

What about case where words are mixed case, like "Apple apple" becomes "apple" and "apple", count 2.

Yes.

Edge cases: empty text returns empty vec. Text with all non-alphanumeric, like "!!!", returns empty. Text with single word.

Now, the code uses only standard library, no main function. So the code should be correct.

Now, the code needs to be written in a single fenced code block, with exactly the function.

Make sure to use the correct imports. The HashMap is from std::collections.

So the code should be:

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
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}

Yes, that should be correct.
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
        let lower = word.to_lowercase();
        *freq.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}
```