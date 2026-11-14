<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs should be sorted by count descending and then by word ascending. Let me think about how to approach this.

First, I have to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So anything that's not alphanumeric separates words. So I need to split the text on non-alphanumeric characters. How do I do that in Rust?

Hmm, maybe using regex? But the problem says to use only the standard library. Oh right, so no regex. So I need to split the text into words by checking each character. Alternatively, I can split the text using split_whitespace, but that splits on whitespace only. But the problem says that any non-alphanumeric character separates words. So maybe I need to split on any non-alphanumeric.

Wait, perhaps I can iterate through the text, collect sequences of alphanumeric characters as words. So I can loop through each character, and when I find an alphanumeric, start collecting until I hit a non-alphanumeric. That way, I can split the text into words properly.

So, let's think about that. Initialize a vector to hold the words. Then, iterate over each character in the text. When I encounter a character that is alphanumeric, start building a word. Continue adding characters until I hit a non-alphanumeric. Then, add that word to the vector. But I have to handle the case where the text ends with alphanumeric characters.

Alternatively, I can split the text into tokens, each being a word. So, for example, using split with a closure that checks if a character is alphanumeric. Wait, but split uses a separator. So maybe I can split using split(|c: char| !c.is_alphanumeric()), which would split the text into words wherever there's a non-alphanumeric character. That sounds right. Because split takes a closure that returns true when the character is a separator. So splitting on any non-alphanumeric.

Yes, that's a good approach. So text.split(|c: char| !c.is_alphanumeric()). Then, each element in the iterator is a word. But wait, this would split on any non-alphanumeric, so consecutive non-alphanumeric would split into empty strings. So I need to filter out empty strings.

So, I can collect the words by splitting and then filtering out empty strings. Like:

let words: Vec<String> = text.split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|s| s.to_lowercase())
    .collect();

Wait, but the words are case-insensitive, so I need to convert them to lowercase. So after splitting, each word is converted to lowercase. Then, we can count the frequency of each word.

Once I have the list of words in lowercase, I can use a HashMap to count the frequencies. So, create a HashMap<String, usize>, iterate over each word, and for each, increment the count.

So:

use std::collections::HashMap;

let mut counts = HashMap::new();
for word in words {
    *counts.entry(word.clone()).or_insert(0) += 1;
}

Then, I need to convert this HashMap into a vector of (String, usize) pairs, sorted by count descending, then word ascending.

So first, collect the entries into a vector. Then sort them. The sort needs to be stable? Well, since when counts are equal, we sort by word ascending. So the sort key would be (-count, word). Because when we sort in descending order of count, we can use negative counts, and then sort in ascending order. Or, we can use a custom comparator.

So, for the vector of (String, usize), we can sort with a comparator that first compares the counts in reverse order, then the words in normal order.

In Rust, the sort method can take a comparator function. So:

let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
result.sort_by(|a, b| {
    // compare counts descending
    if a.1 != b.1 {
        b.1.cmp(&a.1)
    } else {
        a.0.cmp(&b.0)
    }
});

Yes, that should work. Because if the counts are different, we compare them in reverse order (so higher count comes first). If counts are equal, compare the words in ascending order.

Putting it all together:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let words: Vec<String> = text.split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    let mut counts = HashMap::new();
    for word in words {
        *counts.entry(word.clone()).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });
    result
}

Wait, but when we collect the words, we use split and then map to lowercase. So each word is in lowercase. So the keys in the HashMap are lowercase, and the words are compared case-insensitively, which is correct.

Testing this function: for example, if the input is "Hello hello world", the words would be ["hello", "hello", "world"], counts are hello:2, world:1. Sorted by count descending, then word ascending: [("hello", 2), ("world", 1)].

Another example: "Apple apple Banana apple" would become ["apple", "apple", "banana", "apple"], counts: apple:3, banana:1. Sorted as [("apple",3), ("banana",1)].

What about punctuation? Like "Hello,world!" would split into ["Hello", "world"], converted to lowercase ["hello", "world"], counts are each 1. Sorted by word, so ["hello", "world"].

Yes, that seems correct.

Now, check if the code uses only the standard library. Yes, HashMap is from std::collections, and split, filter, map are all standard. So that's okay.

So the code should work.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let words: Vec<String> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    let mut counts = HashMap::new();
    for word in words {
        *counts.entry(word.clone()).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });
    result
}
```