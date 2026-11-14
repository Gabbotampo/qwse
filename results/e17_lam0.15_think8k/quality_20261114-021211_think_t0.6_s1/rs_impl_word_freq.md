<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of tuples with words and their frequencies. The words are alphanumeric, separated by non-alphanumeric characters. The comparison is case-insensitive, and the words are stored in lowercase. The result should be sorted by count descending, and then by word ascending.

First, I need to split the text into words. How do I split on non-alphanumeric characters? Well, I can use the split method with a closure that checks if a character is alphanumeric. Wait, but the split method can take a function that determines if a character is a separator. So maybe I can split the text into words by checking each character.

Alternatively, I can use the split_whitespace method, but that splits on whitespace, but the problem says that anything else separates words. So maybe I need to split on any non-alphanumeric character. So for example, punctuation, spaces, etc.

So the plan is: iterate over the text, split into words, where a word is a sequence of alphanumeric characters. Then, for each word, convert to lowercase, and count the occurrences.

So first, split the text into words. How to do that? Maybe using the split method with a regex, but the problem says to use only the standard library. So no regex. So I need to split the text into words by checking each character.

I can use the split method with a closure that returns true if the character is not alphanumeric. Wait, no: the split method takes a function that returns true if the character is a separator. So for example, text.split(|c| !c.is_alphanumeric()). That would split the text into words, each being a sequence of alphanumeric characters.

Yes. So that gives me the words. Then I need to process each word: convert to lowercase, and count.

So I can collect all the words into a vector, then iterate over them, and count the frequency. But since there might be duplicates, I can use a HashMap to count frequencies.

But since the words are case-insensitive, I should convert each word to lowercase before inserting into the HashMap.

So steps:

1. Split the text into words using split(|c| !c.is_alphanumeric()).
2. For each word in the words, convert to lowercase.
3. Use a HashMap to count the occurrences of each lowercase word.
4. Then, collect the entries of the HashMap into a vector of (String, usize) pairs.
5. Sort this vector first by count descending, then by word ascending.

Now, how to implement this in Rust.

First, splitting the text:

let words: Vec<&str> = text.split(|c| !c.is_alphanumeric()).collect();

But wait, split returns an iterator, so collecting into a Vec<&str> is okay.

Then, for each word, convert to lowercase. But note that the word may have uppercase letters. So for example, "Hello" becomes "hello".

So I can use the to_lowercase() method on each word. But to_lowercase returns a String, so I can collect that into a String.

So, let's create a HashMap:

use std::collections::HashMap;

let mut freq = HashMap::new();

for word in words {
    let lower_word = word.to_lowercase();
    *freq.entry(lower_word).or_insert(0) += 1;
}

Then, collect the entries into a vector of tuples. The entries are (key, value) pairs, so we can collect them into a Vec<(String, usize)>.

So:

let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

Wait, the keys are String, because we called to_lowercase() which returns a String. Wait, no: word is a &str, and to_lowercase() returns a String. So yes, the key is a String.

Then, we need to sort this vector. The sort needs to be by count descending, then by word ascending.

In Rust, we can sort the vector using the sort_by or sort_by_key function.

So, for the sort: first by count in descending order, then by word in ascending order.

So, we can use:

result.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
});

Alternatively, using sort_by_key with a tuple that has (-count, word), so that when sorted, the primary key is -count (so higher counts come first), and secondary is the word (so ascending).

So:

result.sort_by_key(|(word, count)| (-count, word));

Yes, that's a concise way. Because when you sort by key, the tuple (-count, word) will sort first by -count (so higher counts come first), and then by word in ascending order.

So that's better.

Putting it all together:

The function:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words: Vec<&str> = text.split(|c| !c.is_alphanumeric()).collect();
    let mut freq = HashMap::new();

    for word in words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|(word, count)| (-count, word));

    result
}

Wait, but what about empty words? For example, if the text is "a,,b", then splitting would give ["a", "", "b"], but the empty string would be converted to lowercase and counted. But in that case, the empty string is a word? But according to the problem statement, a word is a maximal run of alphanumeric characters. So empty strings are not considered words. So we need to filter out empty words.

Ah, right! The split method would produce empty strings if there are consecutive separators. So for example, "a,,b" would split into ["a", "", "b"]. So the empty string would be considered a word, but it's not alphanumeric. So we need to filter those out.

So in the loop, we should check if the word is non-empty.

So, in the for loop:

for word in words {
    if word.is_empty() {
        continue;
    }
    let lower_word = word.to_lowercase();
    *freq.entry(lower_word).or_insert(0) += 1;
}

Yes. So that's important. Otherwise, empty words would be counted as words, which they are not.

So adding that check.

Another thing: the split method may include empty strings if the text starts or ends with non-alphanumeric characters. For example, "   abc" would split into ["", "", "", "abc"], but after filtering, only "abc" is considered.

So the code now handles that.

Testing with some examples.

For example, text "Hello, world! Hello" should split into ["Hello", "world", "Hello"], then converted to lowercase: "hello", "world", "hello". Then the count is hello: 2, world: 1. The result should be [("hello", 2), ("world", 1)].

Another example: text "a,,b" would split into ["a", "", "b"], after filtering, ["a", "b"], so counts a:1, b:1. Sorted by count descending (same), then by word ascending, so ["a", "b"].

Another edge case: empty text. Then words is empty, so returns empty vector.

Another case: text with all non-alphanumeric, like "!!!", then words is ["", "", ""], filtered out, returns empty.

So the code now should handle that.

So the final code includes the check for empty words.

So the function becomes:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words: Vec<&str> = text.split(|c| !c.is_alphanumeric()).collect();
    let mut freq = HashMap::new();

    for word in words {
        if word.is_empty() {
            continue;
        }
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|(word, count)| (-count, word));

    result
}

Wait, but the key in the HashMap is a String, which is the lowercase version of the word. So when we collect into the result, the keys are already Strings.

Yes.

So this should work.

Now, check the sorting. For example, if two words have the same count, they are sorted by word ascending. The sort_by_key uses (-count, word), which when sorted in ascending order, the first element is -count, so higher counts come first. For same counts, the word is compared in ascending order.

Yes.

So this should be correct.

I think that's all. Now, write the code in a fenced block.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words: Vec<&str> = text.split(|c| !c.is_alphanumeric()).collect();
    let mut freq = HashMap::new();

    for word in words {
        if word.is_empty() {
            continue;
        }
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }

    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|(word, count)| (-count, word));

    result
}
```