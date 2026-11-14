<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are word frequencies, sorted by count descending and then word ascending. Let's break down the problem step by step.

First, the function needs to split the text into words. The definition of a word here is a maximal run of ASCII alphanumeric characters. So any sequence of letters (both upper and lower case) and numbers is considered a word. Everything else (like spaces, punctuation, etc.) separates words.

So, the first step is to split the input text into words. How can I do that in Rust using only the standard library? Well, maybe using the split method with a closure that checks if a character is alphanumeric. Wait, but the split method can take a function that determines if a character is a separator. Alternatively, maybe using split_whitespace and then processing each word? Wait, no, because split_whitespace splits on any whitespace, but the problem says that any non-alphanumeric character is a separator. So for example, if there's a hyphen, that's a separator. So the split method needs to split on any non-alphanumeric character.

So perhaps, I can split the text into words by using split with a predicate function that checks if a character is alphanumeric. Wait, but split takes a function that returns true if the character is a separator. So for example, text.split(|c: char| !c.is_alphanumeric()). That would split the text into words, where each word is a sequence of alphanumeric characters.

Yes, that makes sense. So for example, "Hello, world!" would split into ["Hello", "world"].

Once I have the words, I need to process them. But the words are case-insensitive, and they should be returned in lowercase. So for each word, we need to convert it to lowercase, and then count the occurrences.

So the steps are:

1. Split the input text into words using split(|c| !c.is_alphanumeric()).
2. For each word, convert it to lowercase.
3. Count the frequency of each lowercase word.
4. Sort the frequency map by count descending, then by word ascending.
5. Return a vector of (word, count) pairs.

Now, how to implement this in Rust.

First, split the text into words. Then, collect them into a Vec<String>, converting each to lowercase.

Wait, but the split method returns an iterator of &str. So for each word in the iterator, we can convert it to lowercase using to_lowercase(). Then, collect into a HashMap<String, usize> to count frequencies.

So the steps:

- Split the text into words, then process each word into lowercase.

So for example:

let words: Vec<String> = text.split(|c| !c.is_alphanumeric())
    .map(|word| word.to_lowercase())
    .collect();

Then, we can use a HashMap to count the frequencies. Let's create a HashMap where the key is the lowercase word, and the value is the count.

So:

use std::collections::HashMap;

let mut freq = HashMap::new();

for word in words {
    *freq.entry(word).or_insert(0) += 1;
}

Alternatively, using the iterator methods. For example, we can use fold to accumulate the counts.

But perhaps using a HashMap is easier.

Once we have the frequencies, we need to convert them into a vector of (String, usize) pairs. Then sort them by count descending, then by word ascending.

So, let's collect the entries into a vector:

let mut freq_vec: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

Then, sort the vector. The sort needs to be first by count descending, then by word ascending.

In Rust, the sort method can take a closure. So:

freq_vec.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Wait, because when sorting in descending order, we want to compare b.1 with a.1. So if b.1 is greater than a.1, then the order is correct. So for the first comparison, if the counts are equal, then we compare the words in ascending order.

So the closure for sort_by would be:

sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp,Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Yes. So that's how we sort.

Putting all together, the function would be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut freq = HashMap::new();

    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .map(|s| s.to_lowercase())
    {
        *freq.entry(word).or_insert(0) += 1;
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

Wait, but the split method returns an iterator of &str. So for each word in that iterator, we convert to lowercase, and then collect into a Vec<String>?

Wait, the code above splits the text into words, then maps each word to lowercase, then collects into a Vec<String>?

Wait, the code is:

text.split(...) gives an iterator of &str. Then, for each word, we call .to_lowercase() which returns a String. So the code is:

text.split(|c| ...).map(|s| s.to_lowercase()).collect()

So that's correct.

But the code for the loop is:

for word in text.split(...).map(...) { ... }

So that's okay.

But in the code above, the loop is:

for word in text.split(|c| ...).map(|s| s.to_lowercase()) { ... }

So that's correct.

Then, the code builds the HashMap, and then converts it into a Vec, then sorts.

Yes.

But the code uses the split method. Let me check if that works. For example, the split method with a closure that returns true for separators. So the split method splits the text into words whenever a separator is found. So the split is correct.

Testing edge cases: for example, empty text, or text with all separators. For example, "   " would split into an empty iterator. So the HashMap would be empty. Which is correct.

Another example: "Hello hello" would split into ["Hello", "hello"], then converted to lowercase, so both "hello" and "hello", so the count is 2.

Another example: "Hello,world!" would split into ["Hello", "world"], which are converted to lowercase, and counts as 1 each.

Now, the sorting. The code sorts the vector by count descending, then word ascending. So for two words with the same count, the one with the lex smaller word comes first.

Yes.

So the code seems correct.

Now, the function is supposed to return a Vec<(String, usize)>, which is exactly what is done here.

Now, the code uses the standard library, no external crates. So the code is okay.

But the code uses the HashMap and the sort_by. So the code should be correct.

Now, let's write the code.

The function is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

So the code:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut freq = HashMap::new();

    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .map(|s| s.to_lowercase())
    {
        *freq.entry(word).or_insert(0) += 1;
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

Wait, but the code uses the 'use' statement inside the function. That's allowed. Because the function is in the scope, and the use statement brings HashMap into scope.

Yes.

But in Rust, the 'use' statement inside a function is allowed.

So that should be okay.

Another thing to note: the split method's closure takes a char, and returns true if it's a separator. So the split is correct.

Another thing to check: the split method returns an iterator of &str, which is then converted to lowercase. So the code is correct.

Yes.

So this should work.

Testing the code with some examples.

For example, input "Hello hello, world!" would split into ["Hello", "hello", "world"], then converted to lowercase, so "hello", "hello", "world". The frequencies are hello: 2, world: 1. So the result is [("hello", 2), ("world", 1)].

Another example: "a a a b b" would split into ["a", "a", "a", "b", "b"], so counts are a:3, b:2. So the result is [("a",3), ("b",2)].

Another example: "A a a B b" would split into ["A", "a", "a", "B", "b"], converted to lowercase: ["a", "a", "a", "b", "b"], so counts a:3, b:2. So the result is [("a",3), ("b",2)].

Another example: if there are two words with same count, like "apple banana apple banana", the counts are apple:2, banana:2. The sorted order would be apple and banana, but since they are same count, sorted by word ascending. So apple comes before banana.

So the code should sort them correctly.

So the code seems correct.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let mut freq = HashMap::new();

    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .map(|s| s.to_lowercase())
    {
        *freq.entry(word).or_insert(0) += 1;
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