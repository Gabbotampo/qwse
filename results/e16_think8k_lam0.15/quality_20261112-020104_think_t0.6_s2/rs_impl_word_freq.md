<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of tuples with (word, count) pairs. The words are case-insensitive, so they should be returned in lowercase. Also, the pairs need to be sorted by count descending, then by word ascending. And I have to use only the standard library.

First, I need to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So any non-alphanumeric character is a separator. So splitting on non-alphanumeric characters.

How to split the text into words? Maybe using regex? Wait, but the problem says to use only the standard library. Oh right, so no regex. So I need another way.

Hmm, maybe iterate through each character and group consecutive alphanumeric characters as words. So, I can loop through each character in the text, and whenever I find an alphanumeric character, start building a word, and keep adding until I hit a non-alphanumeric. Then, when I find a non-alphanumeric, if I was building a word, add it to the list and reset.

Alternatively, I can split the text into words by splitting on any non-alphanumeric character. So, using split with a predicate. Wait, the split method can take a closure that determines if a character is a separator. So, for each character, if it's not alphanumeric, then split there.

Wait, the split method can be used with a closure. For example, text.split(|c: char| !c.is_alphanumeric()). But wait, that would split on any character that is not alphanumeric. So that would split the text into words, which are sequences of alphanumeric characters. That sounds right.

So, for example, "Hello, world!" would split into ["Hello", "world"].

But wait, what about empty strings? Like if the text starts or ends with non-alphanumeric characters. For example, ",hello world," would split into ["", "hello", "world", ""]. So I need to filter out empty strings.

So, the steps would be:

1. Split the text into words using split(|c| !c.is_alphanumeric()), then collect into a Vec<String> but filtering out empty strings.

Wait, but the split method returns an iterator of &str. So I need to collect those into String, and filter out empty ones.

So, let's do:

text.split(|c| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|s| s.to_string())
    .collect::<Vec<String>>()

But wait, that would split the text into words. Then, for each word, we need to process them case-insensitively. So, convert each word to lowercase.

So, after splitting, we can convert each word to lowercase. So:

text.split(|c| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|s| s.to_lowercase())
    .collect::<Vec<String>>()

Yes. Then, we need to count the frequency of each word. So, we can use a HashMap to count. For each word in the list, increment the count in the map.

So, let's create a HashMap<String, usize>, then iterate over the words, and for each word, insert into the map, incrementing the count.

Once we have the counts, we need to convert the HashMap into a vector of (String, usize) pairs, then sort them.

The sorting needs to be first by count descending, then by word ascending.

So, the steps are:

- Split text into words, convert to lowercase, filter empty.
- Count frequencies using a HashMap.
- Convert HashMap into a vector of tuples.
- Sort the vector with the specified criteria.

Now, implementing this in Rust.

First, the function signature is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

So, let's start coding.

Inside the function:

Use a HashMap to count. So:

use std::collections::HashMap;

But the problem says to use only the standard library, which is allowed.

So:

let mut counts = HashMap::new();

Then, for each word in the split and processed words:

for word in words {
    *counts.entry(word.to_lowercase()).or_insert(0) += 1;
}

Wait, but the words are already converted to lowercase. So, no need to do that again. Wait, in the earlier step, we have already converted each word to lowercase. So, the words variable is a Vec<String> where each string is lowercase.

So, the code would be:

let words: Vec<String> = text.split(|c| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|s| s.to_lowercase())
    .collect();

Then, for each word in words:

for word in &words {
    let count = counts.entry(word.clone()).or_insert(0);
    *count += 1;
}

Alternatively, using the HashMap's entry API.

Once we have the counts, we need to collect them into a vector of tuples. So:

let mut freq: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();

Then, sort this vector. The sort needs to be first by count descending, then by word ascending.

So, we can use sort_by with a custom comparator.

freq.sort_by(|a, b| {
    // Compare counts first
    let count_cmp = b.1.cmp(&a.1);
    if count_cmp != std::cmp::Ordering::Equal {
        count_cmp
    } else {
        a.0.cmp(&b.0)
    }
});

Alternatively, using sort_by_key with a tuple that reverses the count and keeps the word.

But for sort_by_key, we can do:

freq.sort_by_key(|&(ref word, count)| (count, word));

Wait, because when we sort by (count, word), the count is in ascending order. But we want count descending. So, we can reverse the count by multiplying by -1, but since usize is unsigned, we can't. So, another way is to use a key that is (-count, word), but since we want descending count, the key would be (-count, word), and then sort in ascending order. Because for example, if count is 5, then -count is -5, which is less than -4. So when sorted in ascending order, higher counts come first.

So:

freq.sort_by_key(|&(ref word, count)| (-count, word));

Yes, that would sort first by count descending (because -count is smaller for larger counts), then by word ascending.

Alternatively, using sort_by with a closure.

But the first approach with sort_by_key is concise.

So putting it all together.

Now, putting all the steps into code.

Wait, but in the code, the words are already in lowercase. So the HashMap keys are lowercase.

So the code would be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    let words: Vec<String> = text.split(|c| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    for word in &words {
        *counts.entry(word.clone()).or_insert(0) += 1;
    }
    let mut freq: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|&(ref word, count)| (-count, word));
    freq
}

Wait, but the words are collected as Vec<String>, and then we iterate over &words, cloning each word. But in the counts, the keys are String. So that's okay.

But perhaps, in the for loop, we can do:

for word in &words {
    let count = counts.entry(word.to_string()).or_insert(0);
    *count += 1;
}

Wait, but word is a &String, so word.to_string() would clone it. But since we are collecting the words into a Vec<String>, and then iterating over references, maybe it's better to clone each word.

Alternatively, maybe we can collect the words into a Vec<String>, then iterate over them, and for each word, insert into the counts.

But in the code above, for word in &words, then word.clone() is called. So that's correct.

But perhaps, in the code, we can avoid cloning by using references. Wait, but the counts are HashMap<String, usize>, so the keys are String. So we need to insert String into the HashMap.

So, in the loop, for each word in words (which is a Vec<String>), we can take the word by value, but since we are iterating over &words, which are &String, we need to clone.

Alternatively, we can collect the words into a Vec<String> and then iterate over them by value. Let me think.

If we have:

let words: Vec<String> = ...;

Then, for word in words { ... }

But in that case, the loop variable word is a String. So, we can insert into counts as:

counts.entry(word).or_insert(0) += 1;

But wait, inserting into the HashMap would take ownership of the word. But since we are iterating over words, which is a Vec<String>, and we are moving each word into the HashMap. But that's okay, because we are not using the words anymore after that.

So, modifying the code:

let words: Vec<String> = ...;

for word in words {
    *counts.entry(word).or_insert(0) += 1;
}

That's better, because we avoid cloning. So the code would be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    let words: Vec<String> = text.split(|c| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    for word in words {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|&(ref word, count)| (-count, word));
    freq
}

Yes, that's better. Because in the for loop, we are moving each word into the counts. So no need to clone.

Now, testing this code.

For example, input "Hello, hello world!" would split into ["Hello", "hello", "world"], then converted to lowercase ["hello", "hello", "world"]. So counts would be {"hello": 2, "world": 1}. Then the freq vector would be [("hello", 2), ("world", 1)], sorted by count descending, then word ascending. Which is correct.

Another example: "Apple apple banana Apple" would split into ["Apple", "apple", "banana", "Apple"], converted to lowercase ["apple", "apple", "banana", "apple"], counts {"apple":3, "banana":1}. Sorted as [("apple",3), ("banana",1)].

Edge cases: empty string? Then words is empty, returns empty vector. Text with all non-alphanumeric, like "!@#", returns empty. Text with one word, like "Test", returns [("test",1)].

What about words with numbers? Like "Hello123 world456", split into ["Hello123", "world456"], converted to lowercase. Counts would be each once.

What about case-insensitive? Like "Hello hello" becomes ["hello", "hello"], count 2.

So the code seems correct.

Now, the sort_by_key part. The key is (-count, word). So for two entries with same count, the word is compared in ascending order. Which is correct.

Yes.

So the code should work.

Now, check if the code uses only standard library. Yes, HashMap, split, filter, map, collect, etc., are all from std.

So the code is correct.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    let words: Vec<String> = text.split(|c| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    for word in words {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut freq: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    freq.sort_by_key(|&(ref word, count)| (-count, word));
    freq
}
```