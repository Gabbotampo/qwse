<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of tuples with (word, count) sorted by count descending and then word ascending. Let me think about how to approach this.

First, I have to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So, I need to split on any non-alphanumeric characters. How do I do that in Rust? Oh right, I can use regex, but wait, the problem says to use only the standard library. So maybe I can't use regex. Hmm, what's another way?

Alternatively, I can iterate through the characters and collect sequences of alphanumeric characters. So, I'll loop through each character in the text, check if it's alphanumeric. When I find one, start collecting until I hit a non-alphanumeric. That way, I can split the words manually.

Once I have the words, I need to process them case-insensitively. So, convert each word to lowercase. Then, count the frequency of each word. For that, I can use a HashMap where the key is the lowercase word and the value is the count.

After collecting all the counts, I need to sort the vector. The sorting criteria are: first by count descending, then by word ascending. So, when sorting, I'll compare the counts in reverse order and then the words normally.

Let me outline the steps:

1. Split the input text into words, ignoring non-alphanumeric characters.
2. Convert each word to lowercase.
3. Count the occurrences of each word using a HashMap.
4. Convert the HashMap into a vector of (word, count) pairs.
5. Sort the vector: primary key is count descending, secondary key is word ascending.
6. Return the sorted vector.

Now, splitting the text into words. Let's think about how to implement that. I can iterate through each character, track whether I'm inside a word. When I encounter an alphanumeric character, start a new word if not already in one. When I hit a non-alphanumeric, if I was collecting a word, add it to the list and reset the buffer. At the end, check if there's any remaining word in the buffer.

For example, text: "Hello, world!" would split into ["hello", "world"].

Once the words are collected, process them. Then use a HashMap<String, usize> to count. For each word in the list, insert into the map, incrementing the count.

Then, collect the entries into a vector of tuples. Sort that vector with a custom comparator. In Rust, the sort_by method can be used with a closure that compares the counts in reverse and then the words.

Wait, how to sort by count descending and then word ascending. So for two elements a and b:

if a.count != b.count, then compare counts in reverse (so higher comes first). If counts are equal, compare words normally (ascending).

So the closure would be: |a, b| {
    if a.1 != b.1 {
        b.1.cmp(&a.1)
    } else {
        a.0.cmp(&b.0)
    }
}

Yes.

Now, let's code this step by step.

First, the function signature: pub fn word_freq(text: &str) -> Vec<(String, usize)>.

Inside the function:

Initialize a vector to hold the words. Also, a buffer to collect characters of the current word.

Loop over each character in text:

for c in text.chars() {
    if c.is_alphanumeric() {
        if current_word.is_empty() {
            current_word.push(c);
        } else {
            current_word.push(c);
        }
    } else {
        if !current_word.is_empty() {
            words.push(current_word);
            current_word.clear();
        }
    }
}

After the loop, check if current_word is not empty and push it.

Then, convert each word to lowercase. Wait, but when we collect the words, they are in their original case. So after collecting, we need to process each word to lowercase.

Wait, but in the splitting step, we are collecting the original characters. So for example, "Hello" would be collected as "Hello". Then we need to convert that to lowercase.

So, after collecting all words into the vector, we can iterate over them, convert each to lowercase, and then count.

But maybe it's better to convert to lowercase during the splitting process. Hmm, but that's optional. Let's see: perhaps collect the original words first, then process them to lowercase.

So:

let words: Vec<String> = text.split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|s| s.to_lowercase())
    .collect();

Wait, but split on non-alphanumeric. Wait, the split method splits on the separator. So if we split using split(|c| !c.is_alphanumeric()), then each element is a word. But wait, that would split on any non-alphanumeric, so consecutive non-alphanumerics would result in empty strings. So we need to filter those out.

Yes, so that's a way to split. But does this handle the case correctly? Let me think. For example, "Hello,,world" would split into ["Hello", "", "world"], then filter to ["Hello", "world"].

Yes. So this seems like a cleaner way to split the words. But wait, the split method splits on the separator, and returns the parts. So the split is done on each occurrence of the separator. So this approach would work.

So using split(|c| !c.is_alphanumeric()), then filter out empty strings, then map to lowercase.

So that's better than manually iterating through each character. So that's a way to split.

Then, count the frequency. So:

use std::collections::HashMap;

let mut counts = HashMap::new();

for word in words {
    *counts.entry(word).or_insert(0) += 1;
}

Then, collect the entries into a vector:

let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();

Then sort the result.

result.sort_by(|a, b| {
    if a.1 != b.1 {
        b.1.cmp(&a.1)
    } else {
        a.0.cmp(&b.0)
    }
});

Return result.

Putting it all together:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words: Vec<String> = text.split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    
    let mut counts = std::collections::HashMap::new();
    for word in words {
        *counts.entry(word).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });
    result
}

Wait, but the split method splits on each occurrence of the separator. So for example, "Hello,world" would split into ["Hello", "world"], which is correct. And "Hello, world" would split into ["Hello", "world"], which is correct.

Testing edge cases: empty string? Then words is empty, counts is empty, returns empty vector.

What about words with numbers? Like "hello123" is considered a word. Yes, because alphanumeric includes numbers.

Case insensitivity: converting to lowercase handles that.

Sorting: for example, if two words have the same count, they are sorted in ascending order.

Yes, this should work.

But wait, the split function splits on any non-alphanumeric character. So, for example, if there are multiple consecutive non-alphanumeric characters, they are treated as a single separator. So that's correct.

So this code should satisfy all requirements.

I think that's it. Let me write the code in a fenced block.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words: Vec<String> = text.split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
        .collect();
    
    let mut counts = std::collections::HashMap::new();
    for word in words {
        *counts.entry(word).or_insert(0) += 1;
    }
    
    let mut result: Vec<(String, usize)> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });
    result
}
```