<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. Words are considered case-insensitively, so they should be lowercased in the result. And I have to use only the standard library, no main function.

First, I need to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So anything that's not alphanumeric separates words. So I need to split the text on non-alphanumeric characters.

How to split the text into words? Maybe using regex? But the problem says to use only the standard library. Oh right, so no regex. So I need to split the text into words manually.

So, iterate through each character in the text, and collect characters into a word when they are alphanumeric, and split when a non-alphanumeric is found.

So, the plan is:

1. Split the text into words, splitting on non-alphanumeric characters.
2. For each word, convert it to lowercase.
3. Count the frequency of each lowercase word.
4. Sort the counts: first by count descending, then by word ascending.

So, first, how to split into words. Let's think about processing the text character by character.

Initialize a vector to hold the words. Also, have a current word string.

Loop through each character in text:

- if the character is alphanumeric, add to current word.
- else, if current word is not empty, add to the words vector, then reset current word to empty.
At the end of the loop, check if current word is not empty and add it.

Once we have all the words, we can process them.

Then, for each word, convert to lowercase. For example, using to_lowercase().

Then, count the frequencies. We can use a HashMap for this. The key is the lowercase word, the value is the count.

Once the counts are in the HashMap, we need to collect them into a vector of (String, usize) pairs.

Then, sort the vector. The sort needs to be first by count descending, then by word ascending.

So, for sorting, we can use the sort_by function with a custom comparator.

So, steps:

- Split text into words, handling splitting on non-alphanumeric.
- Convert each word to lowercase.
- Count frequencies using a HashMap.
- Collect into a vector.
- Sort the vector.

Now, how to split the text into words.

Implementing the splitting:

We can loop through each character in the text. For each character, check if it is alphanumeric. If it is, add to current word. Else, if current word is not empty, add to words vector, reset current word. Also, after the loop ends, check if current word is not empty.

So, code:

let mut words = Vec::new();
let mut current_word = String::new();

for c in text.chars() {
    if c.is_alphanumeric() {
        current_word.push(c);
    } else {
        if !current_word.is_empty() {
            words.push(current_word);
            current_word = String::new();
        }
    }
}
// after loop, check if current_word is not empty
if !current_word.is_empty() {
    words.push(current_word);
}

But wait, what about multiple non-alphanumeric characters in a row? For example, "hello,,world" would split into "hello" and "world".

Yes, because whenever a non-alphanumeric is encountered, the current word is added if not empty, and then current_word is reset. So consecutive non-alphanumerics would trigger adding the current word (if any) and reset.

So that's correct.

Once we have the words, we need to process them into lowercase.

So, for each word in words, convert to lowercase.

Then, count frequencies.

So, create a HashMap:

use std::collections::HashMap;

let mut freq = HashMap::new();

for word in words {
    let lower_word = word.to_lowercase();
    *freq.entry(lower_word).or_insert(0) += 1;
}

Then, collect the entries into a vector of (String, usize) pairs.

let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();

Then sort the result.

The sort needs to be first by count descending, then by word ascending.

So, we can sort the vector with:

result.sort_by(|a, b| {
    // compare counts descending
    b.1.cmp(&a.1)
        // if counts are equal, compare words ascending
        .then_with(|| a.0.cmp(&b.0))
});

So, the sort is done with a closure.

Putting it all together.

Now, the function is pub fn word_freq(text: &str) -> Vec<(String, usize)>.

So, the code:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words = Vec::new();
    let mut current_word = String::new();
    
    for c in text.chars() {
        if c.is_alphanumeric() {
            current_word.push(c);
        } else {
            if !current_word.is_empty() {
                words.push(current_word);
                current_word = String::new();
            }
        }
    }
    // handle the last word
    if !current_word.is_empty() {
        words.push(current_word);
    }
    
    let mut freq = std::collections::HashMap::new();
    for word in words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });
    
    result
}

Wait, but the HashMap's key is a String, which is lowercase. So when we collect into the result, the keys are already lowercase. So the result is (String, usize) as required.

Testing some cases.

For example, text "Hello hello, world!" should split into ["Hello", "hello", "world"].

Then lowercased to "hello", "hello", "world".

Counts: hello: 2, world: 1.

Sorted by count descending, then word ascending: [("hello", 2), ("world", 1)].

Another case: "a a a b b c" → counts a:3, b:2, c:1 → sorted by count, then word.

So the code seems correct.

Now, check for edge cases.

Empty text: returns empty vector.

Text with all non-alphanumeric: returns empty.

Text with one word: returns one entry.

What about words with numbers? Like "hello123" → treated as a single word.

Yes, since alphanumeric includes numbers.

Also, the code uses the standard library, no external crates.

Yes, the code uses HashMap, which is in std::collections.

So, the code should be correct.

Now, write the code as a single fenced code block.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut words = Vec::new();
    let mut current_word = String::new();
    
    for c in text.chars() {
        if c.is_alphanumeric() {
            current_word.push(c);
        } else {
            if !current_word.is_empty() {
                words.push(current_word);
                current_word = String::new();
            }
        }
    }
    if !current_word.is_empty() {
        words.push(current_word);
    }
    
    let mut freq = HashMap::new();
    for word in words {
        let lower_word = word.to_lowercase();
        *freq.entry(lower_word).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = freq.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });
    
    result
}
```