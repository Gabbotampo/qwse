<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. Let's break this down.

First, I need to split the input text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So anything that's not alphanumeric separates words. So I need to split the text on non-alphanumeric characters.

How to split the text into words? Maybe using split with a predicate. Oh right, the split method can take a closure. So I can split on any character that is not alphanumeric. Wait, but maybe using split with a regex? But the problem says to use only the standard library, so no regex. So I need to split using the split method with a closure that checks if a character is alphanumeric.

Wait, the split method can take a function that returns true if the character is a separator. So for example, text.split(|c: char| !c.is_alphanumeric()). That would split the text into words, each being a sequence of alphanumeric characters.

Once I have the words, I need to process them. But the words are case-insensitive, and they should be returned in lowercase. So for each word, I need to convert it to lowercase, then count the occurrences.

So the steps are:

1. Split the input text into words using split on non-alphanumeric characters.
2. For each word, convert it to lowercase.
3. Count the frequency of each lowercase word.
4. Sort the frequency map by count descending, then word ascending.

So for the data structure, maybe use a HashMap to count the frequencies. The keys are the lowercase words, and the values are the counts.

But since the result needs to be a vector of (String, usize), I can collect the entries from the HashMap into a vector, then sort them.

So let's outline the steps in code:

- Split the text into words. For example, text.split(|c| !c.is_alphanumeric()). Then, for each word in that iterator, we process it.

Wait, but split returns an iterator of &str. So for each word in that iterator, we can convert it to lowercase, then add to the HashMap.

So:

let mut counts = std::collections::HashMap::new();

for word in text.split(|c| !c.is_alphanumeric()) {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

But wait, the split method splits on the separators, so each word is a sequence of alphanumeric characters. So that's correct.

Once we have the counts, we need to collect them into a vector of (String, usize) pairs. Then sort them.

The sorting needs to be first by count descending, then by word ascending.

So the vector can be created by taking the counts.into_iter().collect(), but the keys are String (since we need to return String, not &str). Wait, the HashMap's keys are String, or are they? Because we converted each word to lowercase, which is a String. Wait, the word is a &str, and we call to_lowercase() on it, which returns a String. So the key in the HashMap is a String.

So, the code would be:

let mut counts = std::collections::HashMap::new();
for word in text.split(|c| !c.is_alphanumeric()) {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Then, collect the entries into a vector. So:

let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();

Wait, but the keys in the HashMap are String, so that's correct. Then, we need to sort this vector.

The sort needs to be first by count descending, then by word ascending. So for the sort, we can use the sort_by method with a closure that compares the counts first, then the words.

So:

result.sort_by(|a, b| {
    // Compare counts descending
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0), // then compare words ascending
        ord => ord,
    }
});

Wait, because if the counts are equal, we need to sort the words in ascending order. So for two entries a and b, if their counts are equal, we compare their words. So if a.0 is lex smaller than b.0, then a comes first. So the sort order for the words is ascending.

So the closure for sort_by would first compare the counts in reverse (so that higher counts come first), and if equal, compare the words in normal order.

Alternatively, the sort can be done with a custom comparator. Let me think: the sort_by function takes a function that returns an Ordering. So for two elements a and b, we want to sort such that if a's count is higher than b's, then a comes first. If counts are equal, then compare the words, and a comes first if its word is lex smaller.

So the closure would be:

result.sort_by(|a, b| {
    let count_cmp = b.1.cmp(&a.1);
    match count_cmp {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
});

Yes, that should work. Because when count_cmp is Equal, we compare the words in ascending order. Otherwise, the count comparison takes precedence.

So putting it all together:

The function word_freq would take the text, split into words, count them, collect into a vector, sort, and return.

Now, putting all that into code.

But wait, the split may have empty words? For example, if the text starts or ends with non-alphanumeric characters, then split would produce empty strings. For example, "hello,,world" would split into ["hello", "", "world"], but the empty strings would be considered as words. But in that case, converting to lowercase would be empty string, which would be counted. But according to the problem statement, words are maximal runs of alphanumeric characters. So empty strings would be considered as words? Well, the split is done on non-alphanumeric characters. So if there are two separators in a row, then the split would produce empty strings. For example, "a,,b" would split into ["a", "", "b"], and the empty string would be considered as a word. But according to the problem statement, a word is a maximal run of alphanumeric characters. So empty strings are not considered words. So we need to filter out empty words.

Ah, right! So the split may produce empty strings. For example, if the text is "a,,b", then the split would produce ["a", "", "b"], and the empty string is considered as a word. But according to the problem statement, a word is a maximal run of alphanumeric characters. So empty strings are not words. Therefore, we need to filter out any empty words.

So in the loop, after splitting, we need to check if the word is not empty. So:

for word in text.split(|c| !c.is_alphanumeric()) {
    if word.is_empty() {
        continue;
    }
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Yes. Because if the word is empty, it's not a valid word. So we skip those.

So that's an important step. Otherwise, empty strings would be counted as words, which is incorrect.

So that's the correction.

Now, putting all together.

So the code:

use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text.split(|c: char| !c.is_alphanumeric()) {
        if word.is_empty() {
            continue;
        }
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}

Wait, but the split uses a closure that takes a char and returns true if it's not alphanumeric. So the split is on any non-alphanumeric character. So that's correct.

Testing this function: for example, input "Hello hello", the split would produce ["Hello", "hello"], then converted to lowercase, so both become "hello", and counts would be 2. Then sorted, which is correct.

Another example: input "A a B b", split into ["A", "a", "B", "b"], converted to lowercase, each is "a", "a", "b", "b". So counts are a:2, b:2. Then sorted by count descending (same), then word ascending. So the result would be [("a", 2), ("b", 2)].

Another case: "apple banana apple", split into ["apple", "banana", "apple"], converted to lowercase, counts: apple:2, banana:1. Sorted by count descending, so apple comes first, then banana.

What about words with numbers? Like "hello123", which is considered a word. Yes, since alphanumeric includes numbers.

So this code should handle that.

Now, the code uses the standard library. The HashMap is from std::collections. So that's allowed.

So the code should be correct.

Now, the code needs to be written as a single fenced code block, with exactly the function.

So the code:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = std::collections::HashMap::new();
    for word in text.split(|c: char| !c.is_alphanumeric()) {
        if word.is_empty() {
            continue;
        }
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}

Wait, but the split method's closure takes a char. So the split is splitting on any character that is not alphanumeric. So that's correct.

Yes.

So that's the code. Let me check if all the parts are there.

Yes. The function is public, returns Vec of (String, usize), and uses only standard library.

So this should be correct.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = HashMap::new();
    for word in text.split(|c: char| !c.is_alphanumeric()) {
        if word.is_empty() {
            continue;
        }
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    result
}
```