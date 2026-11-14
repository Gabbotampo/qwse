<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. 

First, I need to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So anything that's not alphanumeric separates words. So I need to split the text on non-alphanumeric characters.

How to split the text into words? Maybe using the split method with a predicate. Like, split on any character that is not alphanumeric. So for each character in the text, if it's not alphanumeric, it's a separator. So I can split the text into words using split_inclusive or split, but I need to split on the separators.

Wait, the split method in Rust can take a closure. So for example, text.split(|c: char| !c.is_alphanumeric()). Then, each word is the sequence of alphanumerics between the separators.

Once I have the words, I need to process them. Each word should be converted to lowercase, since the comparison is case-insensitive and the result is in lowercase. So for each word in the split, convert to lowercase.

Then, count the frequency of each lowercase word. So I can use a HashMap to count. For each word in the split, insert into the HashMap, incrementing the count.

Once the counts are done, I need to collect the entries into a vector of (String, usize), then sort them. The sorting criteria is first by count descending, then by word ascending.

So steps:

1. Split the text into words, splitting on non-alphanumeric characters.
2. Convert each word to lowercase.
3. Count frequencies using a HashMap.
4. Convert the HashMap into a vector of (String, usize).
5. Sort the vector with the specified criteria.

Now, let's think about the details.

Splitting the text: the split method with a closure. For example, text.split(|c| !c.is_alphanumeric()). But note that split returns an iterator of &str. So each word is a &str. Then, for each word, we need to convert to lowercase.

But what about empty words? For example, if the text starts with a separator, then the first word is empty. But according to the problem statement, words are maximal runs of alphanumerics. So if the text is "a b", then the words are "a", "b". If the text is "a-b", then the words are "a", "b". If the text is "a-b-c", then words are "a", "b", "c".

But if the text is "a", then the split will give ["a"], which is correct.

So, for each word in the split, we need to process it. However, words can be empty if there are multiple separators. For example, "a--b" would split into ["a", "", "b"]. But in that case, the empty string would be considered a word. But according to the problem statement, words are maximal runs of alphanumerics. So empty words are not considered words. So we need to filter out empty words.

Wait, the split method on a string with a separator will split on each occurrence. For example, "a--b" would split into ["a", "", "b"]. So we need to filter out empty words.

So, after splitting, we need to filter out any empty strings. So, for each word in the split, if it's not empty, process it.

So, the code would be something like:

text.split(|c| !c.is_alphanumeric())
    .filter(|word| !word.is_empty())
    .map(|word| word.to_lowercase())
    .collect();

But wait, the split method returns an iterator of &str. So for each word in that iterator, we check if it's not empty, then convert to lowercase.

Once we have the lowercase words, we can count them.

So, create a HashMap: let mut counts = HashMap::new();

for word in words {
    *counts.entry(word.to_string()).or_insert(0) += 1;
}

Wait, but the words are already lowercase. So, for each word in the split, we convert to lowercase, then insert into the map.

Once the counts are done, we need to collect the entries into a vector. Then sort.

Sorting: the vector needs to be sorted by count descending, then word ascending.

In Rust, the sort_by method can be used. For the vector of (String, usize), we can sort with a custom comparator.

So, for the vector, we can do:

let mut result: Vec<_> = counts.into_iter().collect();
result.sort_by(|a, b| {
    // compare counts first, descending
    b.1.cmp(&a.1)
        .then_with(|| a.0.cmp(&b.0))
});

Wait, the sort_by function takes a closure that returns an Ordering. So, for two elements a and b, if a's count is higher than b's, then a comes first. So, when we sort in descending order of count, we can compare b.1 and a.1. If b.1 is greater, then the order is a comes after b. So, for the first part, we use b.1.cmp(&a.1). Then, if counts are equal, we compare the words in ascending order. So, a.0.cmp(&b.0) is correct for ascending.

So, the sort_by closure is:

.sort_by(|a, b| {
    b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
})

Wait, the then_with is used to chain the comparison. So, if the counts are equal, then compare the words in ascending order. So, the closure for sort_by would be:

|a, b| {
    match b.1.cmp(&a.1) {
        Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
}

Alternatively, using then_with, which is a method that returns a new Ordering. So, the code could be written as:

.sort_by(|a, b| {
    b.1.cmp(&a.1)
        .then_with(|| a.0.cmp(&b.0))
})

Which is more concise.

So, putting it all together.

Now, the function signature is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

So, the steps in code:

- Split the text into words, filtering out empty strings, converting to lowercase.

- Count frequencies in a HashMap.

- Convert the HashMap into a vector of (String, usize).

- Sort the vector as described.

Now, code:

use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty())
        .map(|w| w.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut result: Vec<_> = counts.into_iter().collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });
    result
}

Wait, but the code for splitting and processing words:

text.split(|c| !c.is_alphanumeric()) splits on any non-alphanumeric character. Then, filter out empty words. Then, map to lowercase.

Yes.

Testing this code: for example, text "Hello, world!" would split into ["Hello", "world"], then converted to lowercase, so "hello", "world". Counts would be 1 each. Sorted by count descending (same), then word ascending. So the result would be [("hello", 1), ("world", 1)].

Another example: text "a a a b b" would split into ["a", "a", "a", "b", "b"], counts are a:3, b:2. So sorted by count descending, then word ascending. So [("a", 3), ("b", 2)].

Another case: text "A a" would split into ["A", "a"], converted to lowercase, so "a" and "a". counts would be 2 for "a". So the result is [("a", 2)].

Looks good.

Now, the code uses the standard library, which is allowed. The function uses HashMap, which is part of the standard library.

So, the code should be correct.

Now, check for edge cases. For example, text with all non-alphanumeric characters: like "!!!", then split into ["", "", ""], filtered to empty, so counts is empty. So returns empty vector.

Another case: text is empty, returns empty vector.

Another case: text is "123", which is a word. So counts is 1 for "123".

Yes.

So the code should handle all these cases.

Now, the code uses the split method with a closure, which is allowed.

So the code should be correct.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty())
        .map(|w| w.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut result: Vec<_> = counts.into_iter().collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });
    result
}
```