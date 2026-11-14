<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. Let me think about how to approach this.

First, I need to split the input text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So anything that's not alphanumeric separates words. So I need to split the text on non-alphanumeric characters.

How to split the text into words? Maybe using the split method with a closure that checks if a character is alphanumeric. Wait, the split method can take a function that determines if a character is a separator. So for each character in the text, if it's not alphanumeric, it's a separator. So I can split the text into words by splitting on any non-alphanumeric character.

Wait, but the split method in Rust splits on the separator. So for example, if I have a string like "hello,world", splitting on non-alphanumeric would split into ["hello", "world"]. But how to do that?

Ah, right, the split method can take a closure. So text.split(|c: char| !c.is_alphanumeric()). But wait, the split method in Rust splits on the separator, so each time it finds a separator, it splits. So this would split the text into words. But then, each word is a sequence of alphanumeric characters.

So, once I split the text into words, I need to process each word. But words are compared case-insensitively and returned in lowercase. So for each word, I need to convert it to lowercase, then count the occurrences.

So the steps are:

1. Split the text into words using split on non-alphanumeric characters.
2. For each word, convert it to lowercase.
3. Count the frequency of each lowercase word.
4. Sort the frequency map by count descending, then word ascending.

Now, how to implement this in Rust using the standard library.

First, splitting the text. Let me write that:

text.split(|c: char| !c.is_alphanumeric())

But wait, the split method returns an iterator of &str. So for each word, I can take the string and convert to lowercase.

Then, I can collect all the words into a vector, but perhaps it's better to process them as we iterate.

For counting, I can use a HashMap. The key is the lowercase word, the value is the count.

So:

use std::collections::HashMap;

let mut counts = HashMap::new();

for word in text.split(|c: char| !c.is_alphanumeric()) {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Wait, but the split may include empty strings if there are leading or trailing separators. For example, if the text starts with a non-alphanumeric character, then the first split would be an empty string. So we need to filter out empty strings.

So, after splitting, we need to filter out any empty words. So:

text.split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())

So, that would take care of leading and trailing separators.

So, the code for splitting and counting would be:

let mut counts = HashMap::new();

for word in text
    .split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
{
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Then, we need to convert the counts into a vector of (String, usize) pairs, and sort them.

The sorting is first by count descending, then by word ascending.

So, first, collect the entries into a vector. Then sort.

So:

let mut result: Vec<(String, usize)> = counts.into_iter()
    .map(|(k, v)| (k, v))
    .collect();

Then sort the result. The sort needs to be stable? Well, the problem says to sort by count descending, then word ascending. So for the sort, we can use the sort_by method.

So:

result.sort_by(|a, b| {
    // Compare counts first
    let count_cmp = b.1.cmp(&a.1);
    if count_cmp != std::cmp::Ordering::Equal {
        count_cmp
    } else {
        // Then compare words lexicographically
        a.0.cmp(&b.0)
    }
});

Wait, because if counts are equal, then we need to sort the words in ascending order. So for two entries (a, b) where counts are equal, compare the words. So a.0.cmp(&b.0) would be ascending.

But in the sort_by closure, the first argument is a, the second is b. So if we want to sort in ascending order, then a.0.cmp(&b.0) would return Less if a is smaller than b. So the sort would arrange them in ascending order.

So the sort is done by first comparing the counts in descending order (so b.1.cmp(&a.1) would be the same as comparing a.2 and b.2 in reverse). Then, if counts are equal, compare the words in ascending order.

So the closure is correct.

Putting it all together:

So the function is:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = std::collections::HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
    {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter()
        .map(|(k, v)| (k, v))
        .collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        if count_cmp != std::cmp::Ordering::Equal {
            count_cmp
        } else {
            a.0.cmp(&b.0)
        }
    });
    result
}

Wait, but the key in the counts is a String (since we used to_lowercase() which returns a String). So when we collect into the result, the keys are already String. So that's correct.

Wait, the counts are built by using the lower case string as the key. So the keys are String, and the value is the count. So when we collect into the result, the entries are (String, usize), which is exactly what the function returns.

So that should work.

Testing some cases:

For example, input "Hello hello", the split would split into ["Hello", "hello"], then converted to lowercase, so both are "hello". So counts would be {"hello": 2}.

Another case: "A a" would split into ["A", "a"], both converted to "a", count 2.

Another case: "Cat cat dog" would split into ["Cat", "cat", "dog"], converted to lowercase, counts are "cat":2, "dog":1.

Sorting would order "cat" first, then "dog".

Another edge case: empty string. Then the split would have no words, so returns empty vector.

Another case: text with multiple separators, like "hello,,world", split into ["hello", "world"], counts are 1 each.

So the code should handle all that.

Now, I need to make sure that I'm using only the standard library. The code uses HashMap, which is part of std::collections. The split and filter are methods from the iterator. The to_lowercase is a method on &str, which is part of the standard library. So that's all okay.

So the code should be correct.

Now, write the code in a fenced code block.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
    {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        if count_cmp != std::cmp::Ordering::Equal {
            count_cmp
        } else {
            a.0.cmp(&b.0)
        }
    });
    result
}
```