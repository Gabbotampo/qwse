<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of tuples with words and their frequencies. The words are defined as maximal runs of alphanumeric characters, and they should be compared case-insensitively but stored in lowercase. Also, the result needs to be sorted by count descending and then by word ascending. And I have to use only the standard library, no main function.

First, I need to split the text into words. How do I split on non-alphanumeric characters? Oh right, I can use the split method with a closure that checks if a character is alphanumeric. Wait, but the split method takes a function that returns true if the character is a separator. So maybe I can split on any character that is not alphanumeric.

So, text.chars().filter(|c| c.is_alphanumeric()).collect::<String>()? No, that would merge all alphanumerics into one string, but that's not splitting into words. Wait, no. Because words are maximal runs, so splitting on non-alphanumeric characters. So maybe I can split the text into words by splitting on any non-alphanumeric character.

But how to do that in Rust? The split method can take a function. So maybe something like text.split(|c: char| !c.is_alphanumeric()). But then each word is a substring. However, this would split on any non-alphanumeric, so consecutive non-alphanumerics would split into empty strings. So I need to filter out empty strings.

So perhaps:

text.split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|word| word.to_lowercase())

But wait, the split method returns an iterator of &str. So for each word in that iterator, we convert to lowercase and then count.

So the steps are:

1. Split the text into words, splitting on non-alphanumeric characters.
2. Filter out any empty strings (which can happen if there are multiple separators).
3. Convert each word to lowercase.
4. Count the frequency of each word.
5. Sort the resulting pairs by count descending, then word ascending.

Now, how to count frequencies. I can use a HashMap. So:

use std::collections::HashMap;

Then, create a HashMap<String, usize>, iterate over each word, and for each, increment the count.

But since the words are in lowercase, we need to make sure that the keys are lowercase. So when we split, we convert each word to lowercase.

So the code steps:

- Split the text into words, filter empty, convert to lowercase.
- For each word, insert into a HashMap, incrementing the count.
- Then, collect the entries into a vector of (String, usize) pairs.
- Sort the vector: first by count descending, then by word ascending.

Now, for the sorting. The standard way is to use the sort_by or sort_by_key function. For descending count, we can use reverse. For example:

vec.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        Ordering::Equal => a.0.cmp(&b.0),
        _ => _,
    }
});

Or using sort_by_key with a tuple where the first element is the negative count (so that when sorted ascending, it's like descending count), and the second element is the word. But since we want to sort by count descending, then word ascending, the key could be (-count, word). Then sort by the key in ascending order.

So for the sort:

let mut freq: Vec<_> = ...;
freq.sort_by_key(|&(ref word, count)| (count, word));

Wait, no. Because if we use (count, word) as the key, then when we sort in ascending order, higher counts come first, and for same counts, words are sorted in ascending order. Exactly what we need.

Wait, let me think. Suppose we have two entries (word1, count1) and (word2, count2). When sorted by key (count, word), the order is determined first by count in ascending order. So if count1 > count2, then (count1, word1) is considered larger than (count2, word2), so when we sort in ascending order, the higher count comes first. So the key is (count, word), and we sort in ascending order. That would give the desired result: descending count, then ascending word.

Wait, no. Let me take an example. Suppose we have two entries: (a, 2) and (b, 3). The key for (a,2) is (2, "a"), for (b,3) is (3, "b"). When sorted in ascending order, (2, "a") comes before (3, "b"), so the order would be (a,2) first, then (b,3). But we want higher counts first. So actually, we need to sort by count in descending order. So the key should be (-count, word), and then sort in ascending order. Because if count is higher, -count is lower, so when sorted ascending, higher counts come first.

Alternatively, we can sort by count in reverse. So:

freq.sort_by(|a, b| {
    b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
});

This compares the counts in reverse order (so higher counts first), and if counts are equal, compares the words in ascending order.

But for the key approach, using sort_by_key:

freq.sort_by_key(|(word, count)| (-count, word));

Because when we sort by this key in ascending order, higher counts (since -count is smaller for higher counts) come first. And for same counts, the word is sorted in ascending order.

Yes, that would work.

So putting it all together:

First, split the text into words, filter empty, convert to lowercase.

But wait, the split method on &str returns an iterator of &str. So for example, if the text is "Hello, world!", splitting on non-alphanumeric gives ["Hello", "world"], but in the case of "Hello   world", splitting on non-alphanumeric gives ["Hello", "", "", "world"], so we need to filter out empty strings.

So the code:

let words: Vec<String> = text
    .split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|s| s.to_lowercase())
    .collect();

Wait, but the split returns an iterator of &str, and we can collect into a Vec<String> by mapping to String.

But then, for counting, we can use a HashMap:

let mut counts = HashMap::new();
for word in words {
    *counts.entry(word).or_insert(0) += 1;
}

Then, collect the entries into a vector:

let mut freq: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();

Then sort.

But in the code, the words are collected into a Vec<String>, which is fine.

But maybe we can do it without collecting into a Vec first. But for the counting, it's easier to collect the words first.

Now, the function is supposed to return a Vec<(String, usize)>, so the code should be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = std::collections::HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|(word, count)| (-count, word));
    freq
}

Wait, but the split is done on the text, and then each word is converted to lowercase. So that's correct.

Testing this function: for example, input "Hello, world! Hello", the words would be ["Hello", "world", "Hello"], converted to lowercase, so "hello", "world", "hello". The counts would be hello: 2, world:1. Then sorted by count descending, so hello comes first, then world. And if there are multiple words with same count, they are sorted in ascending order.

But what about words with same count and same lowercase? Well, the sort by key would compare the words in ascending order.

So the code should work.

But wait, the split function: in Rust, the split method takes a closure that returns true for separators. So the code is splitting on any character that is not alphanumeric. So yes.

But what about the case where the text starts or ends with non-alphanumeric? For example, "!!!Hello world!!!" would split into ["Hello", "world"], which is correct.

Another test case: "A a A". Split into ["A", "a", "A"], converted to lowercase: ["a", "a", "a"], so count is 3 for "a".

Yes.

Now, the function uses the standard library, no external crates. The only thing is the use of HashMap, which is part of the standard library.

But in the code, the function is written without a main function, as required.

So the code should be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|(word, count)| (-count, word));
    freq
}

But wait, the use of HashMap is inside the function. But in Rust, we can't have a use statement inside a function. Oh right, so I need to bring HashMap into scope.

So the code should have:

use std::collections::HashMap;

But the function is inside a module, but since the user didn't specify, we can assume that the function is in the root, so we can have the use statement at the top.

But the problem says to write the function, and the code should be in one fenced code block. So the complete code would be:

use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|(word, count)| (-count, word));
    freq
}

But the problem says to use only the standard library. So that's fine.

Another thing: the split function uses |c: char| !c.is_alphanumeric(). But the split method for &str takes a function that returns true for separator characters. So yes, that's correct.

Another test case: "Test test TEST" would split into ["Test", "test", "TEST"], converted to lowercase: ["test", "test", "test"], so count is 3 for "test".

Another case: "a b c a" would have counts a:2, b:1, c:1. Sorted by count descending, then word: a, then b and c. So the order would be (a, 2), (b, 1), (c, 1).

Yes.

So the code should be correct.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|(word, count)| (-count, word));
    freq
}
```