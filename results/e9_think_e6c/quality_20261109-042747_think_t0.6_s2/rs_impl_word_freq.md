<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are (word, count), sorted by count descending and then word ascending. Let's think through the steps.

First, splitting the text into words. The definition says a word is a maximal run of ASCII alphanumeric characters. So any sequence of letters (uppercase or lowercase) and numbers is a word. Everything else separates words. So, I need to split the text on any non-alphanumeric character. How to do that in Rust with standard library?

Well, the split method can take a closure. Or maybe using split_whitespace? Wait, no, because split_whitespace splits on any whitespace, but here, words are separated by any non-alphanumeric. So for example, if there's a hyphen, that's a separator. So I need to split on any character that is not alphanumeric.

So, perhaps using split with a predicate. For example, text.split(|c: char| !c.is_alphanumeric()). But wait, that would split the text into words, where each word is a sequence of alphanumeric characters. So that's a good approach.

Once we split into words, we need to process each word. For each word, we need to convert it to lowercase (since case-insensitive comparison and return in lowercase). So for each word, we can to_lowercase().

Then, we need to count the frequency of each word. So we can use a HashMap to count. The keys are the lowercase words, and the values are the counts.

Once we have the counts, we need to convert them into a vector of (String, usize) pairs. Then sort them first by count descending, then by word ascending.

So the steps are:

1. Split the input text into words using split(|c| !c.is_alphanumeric()).
2. For each word, convert to lowercase.
3. Count the occurrences of each lowercase word.
4. Convert the counts into a vector of (String, usize).
5. Sort the vector: first by count (descending), then by word (ascending).

Now, let's think about implementing each step.

For splitting, the split method on &str. So text.split(|c| !c.is_alphanumeric()). But wait, the split method returns an iterator of &str. So each element is a word. However, there might be empty strings if the text starts or ends with non-alphanumeric characters. For example, "hello,world" would split into ["hello", "world"], but "hello,,world" would split into ["hello", "", "world"]. So we need to filter out empty strings. Because a word can't be empty. So after splitting, we need to filter out any empty strings.

So, the code would be something like:

text.split(|c| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())
    .map(|s| s.to_lowercase())

Then collect those into a vector, and count the frequencies.

So for the counting part, we can use a HashMap. For each word in the iterator, we insert into the HashMap, incrementing the count.

Once we have the HashMap, we can collect the entries into a vector of (String, usize), then sort them.

The sorting is a bit tricky. The standard way is to use the sort_by or sort_by_key function. For the sort, we need to sort first by count descending, then by word ascending.

So for the vector of (word, count), the sort key would be (-count, word). Because when sorted, the negative count will put higher counts first. Then, for same counts, the word is sorted in ascending order.

So in Rust, we can use the sort_by_key method. For example:

let mut freq: Vec<_> = ...;
freq.sort_by_key(|x| (-x.1, x.0));

Yes, that would work.

Putting all together:

The function would look like:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let mut counts = std::collections::HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut result: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|x| (-x.1, x.0));
    result
}

Wait, but the HashMap is being converted into a vector of (String, usize). Then sorted.

But the code uses the standard library. So we need to import HashMap from std::collections. But the function is in the standard library, so that's okay.

Wait, the code is using the standard library. So that's allowed.

Now, checking for edge cases. For example, empty text. If the text is empty, then the split would return an empty iterator, so counts is empty, and the result is empty.

Another case: text with all non-alphanumeric characters. Like "!!!", then split would return ["", ""], but filtered to empty, so counts is empty.

Another case: "Hello hello", which would split into ["Hello", "hello"], then to_lowercase becomes "hello" and "hello", so counts would be 2 for "hello".

Another case: "Hello,world!" splits into ["Hello", "world"], both to lowercase.

So that's correct.

Now, the code uses the split with a closure. The split is on any non-alphanumeric character. So that's correct.

But the split method on &str takes a function that returns bool. The closure here is |c: char| !c.is_alphanumeric(). So that's correct.

Then, the filter(|s| !s.is_empty()) removes empty strings.

So that's correct.

So the code should work.

Now, the code uses the standard library. The only thing is that the HashMap is from std::collections. So the code should be okay.

So the final code would be:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut result: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|x| (-x.1, x.0));
    result
}

Wait, but the code uses the split method. Let me check the syntax. The split is called on the text string. The closure is a function that takes a char and returns bool. So that's correct.

Yes.

So the code should work. Let me check the code again.

Another thing: the split is on any non-alphanumeric character. So, for example, the split would split on any character that is not alphanumeric. So, the split is done on each character. For example, "hello-world" would split into ["hello", "world"].

Yes.

So the code should be correct.

Now, the code uses the standard library. So the function is correct.

So the code is written as:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut result: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|x| (-x.1, x.0));
    result
}

But the code is written with the use statement inside the function. But in Rust, the use statement can be inside the function. So that's allowed.

Alternatively, the code can import HashMap in the outer scope. But since the function is in a module, perhaps the code can have the use statement inside the function. But the code is written as a function, so that's okay.

Yes.

So that's the code. Now, the code is correct. Let's check the sorting. The sort_by_key uses (-x.1, x.0) as the key. So when sorted, the vector is ordered by count descending, then word ascending. Which is exactly what is needed.

Yes. So the code is correct.
</think>

```rust
pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;
    let mut counts = HashMap::new();
    for word in text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_lowercase())
    {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut result: Vec<_> = counts.into_iter().map(|(k, v)| (k, v)).collect();
    result.sort_by_key(|x| (-x.1, x.0));
    result
}
```