<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. Let me think about how to approach this.

First, I need to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So any sequence of letters or numbers is a word, and anything else separates them. So I need to split the text on non-alphanumeric characters.

How to split the text into words? Maybe using the split method with a closure that checks if a character is alphanumeric. Wait, but split takes a predicate function. So for each character in the text, if it's not alphanumeric, it's a separator. So I can split the text into words by splitting on any non-alphanumeric character.

Wait, but the split method in Rust splits on the predicate. So for example, text.split(|c: char| !c.is_alphanumeric()). Then, each word is a substring between those separators.

Once I have all the words, I need to process them. But the words are case-insensitive, and they should be returned in lowercase. So for each word, I need to convert it to lowercase, then count the occurrences.

So the steps are:

1. Split the input text into words, splitting on any non-alphanumeric character.
2. For each word, convert it to lowercase.
3. Count the frequency of each lowercase word.
4. Sort the resulting counts first by frequency descending, then by word ascending.

Let me think about the data structures. I can use a HashMap to count the frequencies. The keys will be the lowercase words, and the values are the counts.

So first, split the text into words. Then, iterate over each word, convert to lowercase, and insert into the HashMap.

Once the counts are done, I need to collect the entries into a vector of (String, usize), then sort them.

The sorting needs to be done first by count in descending order, then by word in ascending order. So when sorting, the key for each element would be (-count, word), so that when sorted, higher counts come first, and for same counts, the word in ascending order.

So for the sorting, I can use the sort_by method with a closure that compares the counts and the words.

Now, let's think about the code structure.

The function is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

First, split the text into words. Let's do that with text.split(|c| !c.is_alphanumeric()). But wait, split returns an iterator of &str. So each word is a &str. Then, for each word, we need to convert to lowercase. But we also need to make sure that empty strings are not considered as words. For example, if the text starts with a non-alphanumeric character, the first split may produce an empty string. So we need to filter out empty words.

Wait, for example, if the text is "hello,world", splitting on non-alphanumeric would split into ["hello", "world"], which is correct. But if the text is "hello,,world", splitting would produce ["hello", "", "world"], so we need to filter out the empty strings.

So, after splitting, we need to filter out any empty strings. So the code would be:

text.split(|c| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())

Then, for each of these words, convert to lowercase, and count.

So, let's create a HashMap. Let's use std::collections::HashMap.

So:

use std::collections::HashMap;

Then, create a HashMap<String, usize>, and for each word in the split and filtered list, we process it.

For each word in the iterator:

let word = word.to_lowercase();

Then, increment the count in the HashMap. For example, for each word, we can do:

let count = map.entry(word).or_insert(0);
*count += 1;

Once all words are processed, we need to collect the entries into a vector of (String, usize). Then sort them.

So, collect the entries into a vector:

let mut result: Vec<(String, usize)> = map.into_iter().collect();

Then, sort the result. The sorting is by count descending, then word ascending.

So, we can sort with:

result.sort_by(|a, b| {
    // Compare counts first
    let count_cmp = b.1.cmp(&a.1);
    // If counts are equal, compare words
    match count_cmp {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        _ => count_cmp,
    }
});

Alternatively, we can use a tuple as the sort key. For example, the sort_by_key method could be used with a key that is (-count, word), but since the sort is descending on count, we can use a key that is (count, word) and sort in reverse.

Wait, the sort_by_key method would sort based on the key. So if we use a key of (count, word), then when sorted in reverse order, the higher counts come first. But since we want to sort by count descending, then word ascending, the key would be (count, word), and we can sort in reverse order.

But for that, we can do:

result.sort_by(|a, b| {
    let count_cmp = b.1.cmp(&a.1);
    match count_cmp {
        std::cmp to Equal => a.0.cmp(&b.0),
        _ => count_cmp,
    }
});

Alternatively, we can use the sort_by_key method, but perhaps it's easier to use the sort_by with a closure.

So, putting it all together:

The code would be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut map = HashMap::new();
    for word in text.split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
    {
        let word = word.to_lowercase();
        let count = map.entry(word).or_insert(0);
        *count += 1;
    }
    let mut result: Vec<(String, usize)> = map.into_iter().collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            _ => count_cmp,
        }
    });
    result
}

Wait, but in the split, the closure is |c: char| !c.is_alphanumeric(). So the split is on any non-alphanumeric character. So that's correct. For example, splitting on any separator, which is any character that is not alphanumeric.

But the split method splits the string into substrings whenever the predicate returns true. So for example, if the text is "a,b", split on commas, so the split would give ["a", "b"], which is correct.

Now, the filter is to remove empty strings. For example, if the text is "a,,b", then split would give ["a", "", "b"], and filter removes the empty string.

Then, for each word, convert to lowercase, and count.

Then, collect into a vector of (String, usize). Then sort.

Testing this code.

For example, input "Hello hello,world" would split into ["Hello", "hello", "world"], then converted to lowercase: "hello", "hello", "world". The counts would be "hello": 2, "world": 1. So the result is [("hello", 2), ("world", 1)].

Another example: input "Apple apple, Banana" would split into ["Apple", "apple", "Banana"], converted to lowercase: "apple", "apple", "banana", so counts are apple:2, banana:1. Sorted as [("apple", 2), ("banana", 1)].

Another case: words with same count. For example, "A a B b" would split into ["A", "a", "B", "b"], converted to lowercase: "a", "a", "b", "b". So counts are a:2, b:2. Then sorted by word ascending, so the result would be [("a", 2), ("b", 2)].

Yes, that's correct.

Now, the code uses the standard library. The HashMap is from std::collections. So the code should be okay.

Now, check if the code is correct.

Wait, the split is done with a closure that takes a char and returns true if it's not alphanumeric. So the split is on any non-alphanumeric character, which is correct. The split method splits the string into words separated by any non-alphanumeric character. So that's correct.

The filter removes empty strings. So that's correct.

Then, converting each word to lowercase.

Then, the HashMap counts.

Then, collect into a vector of (String, usize). Then sort.

Yes.

Now, the code is written. But in Rust, the split method's closure is a function that takes a char and returns bool. So the code:

text.split(|c: char| !c.is_alphanumeric())

But in the split method, the closure is called for each character. So that's correct.

So the code should work.

Now, the code needs to be written as a function, and the use of HashMap is allowed.

So the code should be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut map = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
    {
        let word = word.to_lowercase();
        let count = map.entry(word).or_insert(0);
        *count += 1;
    }
    let mut result: Vec<(String, usize)> = map.into_iter().collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            _ => count_cmp,
        }
    });
    result
}

Wait, but the split is on the text. So for example, the split is done on each character. So the split method returns an iterator of &str, each being a word.

Yes.

Now, the code uses the standard library. So that's acceptable.

Testing this code.

Another test case: empty string. Then returns empty vector.

Another case: text with all non-alphanumeric characters, like "!!!", then split into empty strings, filtered out, so returns empty vector.

Another case: text with single word, like "Hello", returns [("hello", 1)].

Yes.

So the code should be correct.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut map = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
    {
        let word = word.to_lowercase();
        let count = map.entry(word).or_insert(0);
        *count += 1;
    }
    let mut result: Vec<(String, usize)> = map.into_iter().collect();
    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            _ => count_cmp,
        }
    });
    result
}
```