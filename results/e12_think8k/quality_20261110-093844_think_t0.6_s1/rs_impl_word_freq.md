<think>
Okay, I need to write a Rust function called word_freq that takes a string and returns a vector of (word, count) pairs. The words are defined as maximal runs of alphanumeric characters, separated by anything else. The comparison is case-insensitive, and the words are returned in lowercase. The result should be sorted by count descending, then word ascending.

First, I need to split the input text into words. How to split on non-alphanumeric characters? Well, in Rust, the standard library has the split method. But splitting on any non-alphanumeric is a bit tricky. Maybe using split_inclusive or split with a predicate.

Wait, the split method can take a closure. So for each character in the text, check if it's alphanumeric. If not, split there. So for example, iterate through the text, split on any non-alphanumeric, and collect the words.

So, the plan is: split the text into words by splitting on any non-alphanumeric character. Then, for each word, convert it to lowercase, and count the occurrences.

So first, split the text into words. How to split? Using split on the text with a closure that checks if a character is not alphanumeric. So text.split(|c: char| !c.is_alphanumeric()). Then, collect those words into a vector.

Once we have the words, we need to process them. For each word, convert to lowercase. Then count the frequency of each lowercase word.

So, we can use a HashMap to count the frequencies. Iterate over each word in the split result, convert to lowercase, and insert into the HashMap with incrementing counts.

Once the counts are done, we need to collect the entries into a vector of (String, usize) pairs. Then sort them first by count in descending order, then by word in ascending order.

For sorting, we can use the sort_by method. The sort_by function can take a closure that compares two elements. For the first key, we compare the counts in reverse (so higher counts come first). If counts are equal, compare the words lexically.

So, steps:

1. Split the text into words using split on non-alphanumeric.
2. For each word, convert to lowercase.
3. Count the occurrences in a HashMap.
4. Convert the HashMap into a vector of (String, usize) pairs.
5. Sort the vector by count descending, then word ascending.

Now, implement this in Rust.

Let's think about the code structure.

The function is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

Inside the function:

- Split the text into words: let words: Vec<&str> = text.split(|c: char| !c.is_alphanumeric()).collect();

Wait, split returns an iterator, so collect into a Vec<&str>.

Then, process each word:

We can use a HashMap<String, usize> to count. For each word in words:

- Convert to lowercase: word.to_lowercase()
- Insert into the map.

So:

use std::collections::HashMap;

let mut counts = HashMap::new();

for word in words {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Then, collect the entries into a vector. The entries are (key, value), which are (String, usize). So:

let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();

Then sort the result.

Sort by count descending, then word ascending.

So, result.sort_by(|a, b| {
    // compare counts first
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

Wait, because we want descending count. So for two elements a and b, if a's count is less than b's, then a should come after b. So when sorting, we can compare b.1 and a.1. If b.1 is greater, then the order is correct.

Alternatively, we can use a closure that sorts with the count in reverse.

So, the sort_by closure can be:

result.sort_by(|a, b| {
    let count_cmp = b.1.cmp(&a.1);
    match count_cmp {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        ord => ord,
    }
});

This way, when counts are equal, it sorts the words in ascending order.

So putting it all together.

Now, the code:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words: Vec<&str> = text.split(|c: char| !c.is_alphanumeric()).collect();
    let mut counts = HashMap::new();

    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp
                ::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}

Wait, but the split function may split on multiple non-alphanumeric characters. For example, if the text is "hello,,world", the split would split on the commas, resulting in ["hello", "world"], which is correct.

Also, words can be empty? For example, if the text is "a,,b", then the split would have ["a", "", "b"]. But in that case, the empty string would be processed. However, the to_lowercase() of an empty string is empty, and the count would be incremented. But in the problem statement, words are maximal runs of alphanumeric. So empty words would be considered as words? Well, the split function splits on non-alphanumeric, so between two non-alphanumeric, it would split into empty words. For example, "a##b" would split into ["a", "", "b"], and the empty string is considered as a word. But according to the problem statement, words are maximal runs of alphanumeric. So empty words are not considered as words. So we need to filter out empty words.

Ah, right! Because the split on non-alphanumeric will split the text into words, but if there are multiple separators, the split will generate empty strings. For example, "a,,b" would split into ["a", "", "b"], and the empty string is considered a word. But according to the problem statement, words are maximal runs of alphanumeric characters. So empty words are not considered words. So we need to filter out any empty words.

So, in the code, after splitting, we need to filter out words that are empty.

So, in the code:

let words: Vec<&str> = text.split(|c: char| !c.is_alphanumeric()).filter(|w| !w.is_empty()).collect();

Yes, that's important. Otherwise, empty words would be counted as words, which is incorrect.

So, adding the filter.

So, the code for words is:

let words: Vec<&str> = text.split(|c: char| !c.is_alphanumeric())
    .filter(|w| !w.is_empty())
    .collect();

That's better.

So, with that, empty words are filtered out.

Now, the rest of the code should be correct.

Testing with some examples.

Example 1: text is "Hello hello"

Split into ["Hello", "hello"], then converted to lowercase, so "hello" and "hello". Counts would be 2. The result is [("hello", 2)].

Another example: text is "A a"

Split into ["A", "a"], converted to lowercase, both "a". Count is 2. Sorted as [("a", 2)].

Another example: text is "a b c a"

Split into ["a", "b", "c", "a"], counts: a:2, b:1, c:1. Sorted by count descending, then word ascending. So the result is [("a", 2), "b", 1, "c", 1].

So the code should handle that.

Now, the code.

Also, note that the split function splits on any non-alphanumeric character, which is correct.

Now, the code should be correct.

So, the final code:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty())
        .collect();

    let mut counts = HashMap::new();

    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}

Yes. Now, the code uses only the standard library. The function returns the correct type. The words are case-insensitive, converted to lowercase. The sorting is correct.

I think that's the correct solution.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty())
        .collect();

    let mut counts = HashMap::new();

    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            ord => ord,
        }
    });

    result
}
```