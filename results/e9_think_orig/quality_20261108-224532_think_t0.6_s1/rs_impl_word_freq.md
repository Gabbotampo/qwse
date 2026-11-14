<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. Let me think about how to approach this.

First, I need to split the input text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So anything that's not alphanumeric separates words. So I need to split the text on any non-alphanumeric character.

How to split the text into words? Maybe using the split method with a closure that checks if a character is alphanumeric. Wait, but split takes a predicate function. So for each character in the text, if it's not alphanumeric, it's a separator. So I can split the text into words by splitting on any non-alphanumeric character.

Wait, but split will split on each occurrence. So for example, if there's a sequence of non-alphanumeric characters, it will split into empty strings. So I need to filter out empty strings.

So steps:

1. Split the text into words, splitting on any non-alphanumeric character. Then filter out any empty strings.

But how to split? Let me think. For example, the text "Hello, world!" would split into ["Hello", "world"].

So, using split with a closure that checks if the character is not alphanumeric. Wait, the split method takes a function that returns true if the character is a separator. So, for example, text.split(|c: char| !c.is_alphanumeric()). Then, collect the words, but we need to filter out empty strings. Because if there are multiple separators, like "a,,b", splitting would give ["a", "", "b"], so we need to filter out the empty strings.

So, words = text.split(|c: char| !c.is_alphanumeric()).filter(|s| !s.is_empty()).collect::<Vec<_>>()

Wait, but split returns an iterator over the substrings. So for example, splitting on non-alphanumeric, then each part is a word. But if the text starts with non-alphanumeric, then the first part is empty. So filtering out empty strings.

Once we have the words, we need to process them. But the words are case-insensitive, and the result should be lowercase. So for each word in the list, convert it to lowercase.

So, for each word in the words list, convert to lowercase, then count the frequency.

So, first, process all words into lowercase. Then count the occurrences.

So, for example, the words "Hello" and "hello" would both be converted to "hello" and counted as one.

So, the plan is:

- Split the text into words, splitting on non-alphanumeric, filter out empty strings.

- Convert each word to lowercase.

- Count the frequency of each lowercase word.

Once we have the frequencies, we need to sort them. The sorting is first by count descending, then by word ascending.

So, the steps:

1. Split into words, filter empty.

2. Convert each word to lowercase.

3. Count frequencies using a HashMap.

4. Collect the items into a vector of (String, usize).

5. Sort the vector: first by count in descending order, then by word in ascending order.

Now, how to implement this in Rust.

First, splitting the text. Let's write:

let words: Vec<&str> = text.split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .collect();

Wait, but split returns an iterator over &str. So that's okay.

Then, for each word, convert to lowercase. So, for example, "Hello" becomes "hello".

We can collect all the lowercase words into a vector. Then, count frequencies.

So, let's create a HashMap. For each word in the words list, we can insert into the HashMap. For example:

use std::collections::HashMap;

let mut counts = HashMap::new();

for word in words {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Then, collect the entries into a vector of (String, usize). So:

let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();

Wait, but the keys are String, since we used to_lowercase() which returns a String. Wait, no: word is a &str, and to_lowercase() returns a String. So, the key in the HashMap is a String. So when we collect into the result, we can just take the key as String.

Wait, the code:

counts is a HashMap<String, usize>, because the key is the lowercased word, which is a String.

So, the entries are (String, usize). So when we collect into the result, we can just take those.

Once we have the result, we need to sort it. The sorting is first by count descending, then by word ascending.

So, we can sort the vector with a custom comparator.

In Rust, the sort function can take a closure. So:

result.sort_by(|a, b| {
    // compare by count descending
    let count_cmp = b.1.cmp(&a.1);
    if count_cmp != std::cmp::Ordering::Equal {
        count_cmp
    } else {
        // if counts are equal, compare word ascending
        a.0.cmp(&b.0)
    }
});

Alternatively, using the reverse of the count, then the word.

Alternatively, using sort_by_key, but for multiple keys.

But for the sort, we can use sort_by with a closure that first compares the counts in reverse, then the words in normal order.

So, the code would be:

result.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
});

Yes, that would work. So, the closure first compares the counts in descending order (since if b.1 is greater than a.1, then it's ordered as b comes first). Then, if counts are equal, compare the words in ascending order.

Putting it all together.

Now, the function is:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .collect();
    
    let mut counts = std::collections::HashMap::new();
    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    
    result
}

Wait, but the counts are a HashMap, and when we collect into_iter(), the entries are (String, usize), so that's correct.

Testing this code.

Let me think about some test cases.

Test case 1: text is "Hello World hello"

Split into ["Hello", "World", "hello"]

Convert to lowercase: ["hello", "world", "hello"]

Counts: hello: 2, world: 1

Result sorted by count descending, then word ascending: [("hello", 2), ("world", 1)]

Another test case: text is "a a a b b c"

Split into ["a", "a", "a", "b", "b", "c"]

Counts: a:3, b:2, c:1. Sorted by count descending, then word: a, b, c.

Another case: text is "A a", split into ["A", "a"], converted to "a" and "a", so count is 2. The result is [("a", 2)].

What about words with numbers? Like "hello123" would be considered as one word. The split is on non-alphanumeric, so numbers are part of the word.

So the code should handle that.

Now, what about empty text? Like text is "". Then split would produce an empty vector. The counts would be empty, and the result is empty.

Another case: text is "   " (only whitespace). Split into empty strings, filtered out, so words is empty. So result is empty.

Now, the code uses the standard library. The split and filter are from the standard library. The HashMap is from std::collections. So that's okay.

So the code should work.

Now, the function is written.

Now, I need to make sure that the code is correct.

Wait, in the split, the closure is |c: char| !c.is_alphanumeric(). So, the split is done on any character that is not alphanumeric. So the split will split the text into words, which are sequences of alphanumerics.

Yes.

So, the code should be correct.

Now, the code uses the standard library, and does not use any external crates. So that's okay.

So, the code should be as written.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .collect();
    
    let mut counts = HashMap::new();
    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    
    result.sort_by(|a, b| {
        match b.1.cmp(&a.1) {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });
    
    result
}
```