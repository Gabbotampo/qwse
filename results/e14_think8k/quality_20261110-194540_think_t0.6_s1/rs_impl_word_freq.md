<think>
Okay, I need to write a Rust function called word_freq that takes a string and returns a vector of (word, count) pairs. The words are defined as maximal runs of alphanumeric characters, separated by anything else. The comparison is case-insensitive, and the words are returned in lowercase. Also, the result needs to be sorted by count descending, and then by word ascending.

First, I need to split the input text into words. How do I split on non-alphanumeric characters? Well, in Rust, the standard library has the split method for strings. But splitting on any non-alphanumeric character might require using a regex, but the problem says to use only the standard library. Oh right, so I can't use regex. So I need to split the text into words by checking each character.

So, the plan is: iterate through each character in the text, collect characters into a word when they are alphanumeric, and split when a non-alphanumeric is found. Then, process each word.

So, first, I'll split the text into words. For that, I can loop through each character, and whenever I encounter a non-alphanumeric, I split the current word (if any) and start a new word. Also, handle leading and trailing non-alphanumeric characters.

Once the words are split, I need to process them case-insensitively. So, convert each word to lowercase, then count the occurrences.

So, for the splitting part:

Initialize a vector to hold the words. Then, have a current_word string. For each character in text:

- if the character is alphanumeric, add to current_word.
- else, if current_word is not empty, add to the words vector, then reset current_word to empty.
- after the loop ends, check if current_word is not empty and add it.

Once the words are split, process each word to lowercase.

Then, create a frequency map. Use a HashMap where the key is the lowercase word, and the value is the count.

Once the map is built, collect the entries into a vector, then sort them.

The sorting is first by count descending, then by word ascending. So, for the sort, we can use the sort_by method with a closure that compares the counts, and if equal, compares the words.

Now, the steps:

1. Split the text into words.

How to split:

Loop through each character, collect into current_word when alphanumeric. When a non-alphanumeric is found, add the current_word to the list (if any), and reset current_word.

So code for splitting:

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
// After loop, check if there's a remaining current_word
if !current_word.is_empty() {
    words.push(current_word);
}

That's how to split the words.

Once we have the words, process each to lowercase.

Then, create a frequency map:

use std::collections::HashMap;

let mut freq = HashMap::new();

for word in &words {
    let lower_word = word.to_lowercase();
    *freq.entry(lower_word).or_insert(0) += 1;
}

Then, collect the entries into a vector of (String, usize) pairs.

let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

Then, sort the result. The sort needs to be first by count descending, then by word ascending.

So, result.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Wait, because for descending count, we compare b.1 vs a.1. So if b.1 is greater than a.1, then the order is a comes after b. So when sorting, the closure returns the ordering. For example, if a has count 2, b has count 3, then b.1 > a.1, so the ordering is b comes before a. So the sort_by function would sort them in descending order of count.

Then, for the same count, we compare the words in ascending order. So if a.0 is "apple" and b.0 is "banana", then a comes before b.

So the sort closure is correct.

Putting it all together:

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
                current
            }
        }
    }
    if !current_word.is_empty() {
        words.push(current_word);
    }

    let mut freq = HashMap::new();

    for word in &words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}

Wait, in the loop for splitting words, the code after the else clause:

if !current_word.is_empty() {
    words.push(current_word);
    current_word = String::new();
}

Wait, in the code above, the code was:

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

Wait, the code after the else clause is: when a non-alphanumeric is found, push current_word and reset. So that's correct.

But in the code above, the code after the else clause is:

if !current_word.is_empty() {
    words.push(current_word);
    current_word = String::new();
}

But in the code written earlier, the code after the else clause was:

if !current_word.is_empty() {
    words.push(current_word);
    current_word = String::new();
}

Yes. Then, after the loop, check if current_word is not empty and push.

So that's correct.

Now, testing some cases.

For example, text "Hello, world!" would split into ["Hello", "world"].

Then, lowercased to "hello", "world".

Counts are 1 each. Sorted by count descending (same), then by word ascending: "hello", "world".

Another case: "Hello hello" → split into ["Hello", "hello"], lowercased to "hello", "hello". Count is 2. So the result is [("hello", 2)].

Another case: "a a a b b" → split into ["a", "a", "a", "b", "b"], lowercased, counts: a:3, b:2. Sorted by count descending, then word ascending: a, b.

Now, code seems correct.

Now, implement the code.

Make sure to use the standard library, no external crates.

Now, the code:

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

    for word in &words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}

Yes, that should work.

Now, check for edge cases:

- Empty text: returns empty vec.
- All non-alphanumeric: returns empty vec.
- Words with mixed case: e.g., "Aa aa" → lower to "aa", "aa" → count 2.

Yes.

Also, the sort is done correctly.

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

    for word in &words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}
```