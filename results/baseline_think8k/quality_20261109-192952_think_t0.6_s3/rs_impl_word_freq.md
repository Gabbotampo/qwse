<think>
Okay, I need to write a Rust function called word_freq that takes a string slice and returns a vector of (String, usize) pairs. The pairs are words and their frequencies, sorted by count descending and then word ascending. Let me think about how to approach this.

First, I need to split the text into words. The problem says a word is a maximal run of ASCII alphanumeric characters. So any sequence of letters or numbers is a word, and everything else separates them. So I need to split the text on non-alphanumeric characters.

How to split the text? Maybe using the split method with a predicate. Like, split on any character that's not alphanumeric. But how to do that in Rust? Oh right, the split method can take a closure. Alternatively, I can use split_inclusive or split with a regex. Wait, but the problem says to use only the standard library. So no regex, right? So I need to split on non-alphanumeric characters.

Wait, the split method can take a function that returns true if the character is a separator. So for each character in the text, if it's not alphanumeric, then it's a separator. So I can split the text into words by splitting on any non-alphanumeric character.

Wait, but split will split the text into parts wherever the separator occurs. So for example, if the text is "hello,world", splitting on non-alphanumeric would split into ["hello", "world"].

So first, I can split the text into words by splitting on any non-alphanumeric character. Then, for each word, convert it to lowercase, and count the occurrences.

So steps:

1. Split the text into words. Each word is a sequence of alphanumeric characters.

2. For each word, convert it to lowercase (since the comparison is case-insensitive and the output is lowercase).

3. Count the frequency of each lowercase word.

4. Sort the frequency map by count descending, then word ascending.

Now, how to split the text into words. Let's think about the split method. The split method can take a closure. For example, text.split(|c: char| !c.is_alphanumeric()). But wait, the split method splits on the separator. So, for example, if we split on a function that returns true for separators, then each split part is a word.

But wait, the split method returns an iterator over the words. So for example, "hello,world".split(|c| c == ',') would split into ["hello", "world"].

So for the text, splitting on any non-alphanumeric character would split into words. But what about multiple separators? Like "hello,,world" would split into ["hello", "", "world"]? Wait, no. Let me think. The split method splits on each occurrence of the separator. So if there are multiple separators, they split into empty strings. For example, "a,,b".split(|c| c == ',') would give ["a", "", "b"].

So, in that case, we need to filter out the empty strings. Because if there are multiple separators, the split will produce empty words. So after splitting, we need to collect the words, and filter out any empty strings.

So the code would be something like:

text.split(|c: char| !c.is_alphanumeric())
    .filter(|s| !s.is_empty())

But wait, the split method returns an iterator of &str. So for each word, we can process it.

So, let's collect all the words into a vector, then process each one.

Once we have the words, we need to count their frequencies. So for each word in the words, convert to lowercase, then count.

So, for example, for each word in the words, we can process it as:

let word = s.to_lowercase();

Then, we can use a HashMap to count the frequencies. The key is the lowercase word, the value is the count.

So, let's create a HashMap: let mut counts = HashMap::new();

for word in words {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Wait, but the words are split into &str, so converting to lowercase is easy.

Once we have the counts, we need to collect them into a vector of (String, usize) pairs. Then sort them.

The sorting is by count descending, then word ascending. So for the sort, we can use the sort_by function.

So, the vector of (String, usize) would be created by taking the entries of the HashMap, converting the keys to String (since the keys are String, but wait, the keys are &str, so we need to collect them into String. Wait, the HashMap's key is a String, or is it a &str?

Wait, in the code, when we do:

let lower = word.to_lowercase();

Which returns a String. Then, we insert that into the HashMap. So the keys are String. So the counts is a HashMap<String, usize>.

So, after collecting all the counts, we can collect them into a vector of (String, usize), then sort.

So, the code would be:

let mut counts = HashMap::new();
for word in words {
    let lower = word.to_lowercase();
    *counts.entry(lower).or_insert(0) += 1;
}

Then, collect into a vector:

let mut result: Vec<_> = counts.into_iter().collect();

Then, sort the result. The sort needs to be by count descending, then word ascending.

So, for the sort, we can use the sort_by method. For two elements a and b, we compare their counts. If a's count is greater than b's, then a comes first. If equal, compare the words lex order.

So:

result.sort_by(|a, b| {
    match b.1.cmp(&a.1) {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
});

Wait, because we want descending order of count. So when comparing a and b, if a's count is less than b's, then we want to sort a after b. So for the sort, we can use a comparator that first compares the counts in reverse order. So, for example, if we use the sort_by with a closure that returns the order.

Alternatively, we can use the reverse of the count. For example, the sort_by is done with a closure that returns the order.

So, the code for the sort would be:

result.sort_by(|a, b| {
    // Compare counts in descending order
    let count_cmp = b.1.cmp(&a.1);
    match count_cmp {
        std::cmp::Ordering::Equal => a.0.cmp(&b.0),
        other => other,
    }
});

Yes, that's correct. Because if the counts are equal, then we compare the words in ascending order. So, if a.0 is less than b.0, then a comes before b.

So, putting it all together.

Now, the function needs to return a Vec<(String, usize)>.

So, putting all the steps into code.

Now, the code:

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    use std::collections::HashMap;

    let words = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty());

    let mut counts = HashMap::new();
    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<_> = counts.into_iter().collect();

    result.sort_by(|a, b| {
        let count_cmp = b.1.cmp(&a.1);
        match count_cmp {
            std::cmp::Ordering::Equal => a.0.cmp(&b.0),
            other => other,
        }
    });

    result
}

Wait, but the split method's closure is |c: char| !c.is_alphanumeric(). So that splits on any non-alphanumeric character. So that's correct. Then, filter out empty strings.

Wait, but what about if the text starts or ends with non-alphanumeric characters? For example, "hello,world!" would split into ["hello", "world", ""], but the filter removes the empty string. So that's correct.

Testing that code.

Now, the function returns a Vec of (String, usize). The counts are stored in the HashMap as String keys, so when we collect into_iter(), the keys are String, and the values are usize. So the result is Vec<(String, usize)>.

Yes.

Now, the code uses the standard library. It uses HashMap, split, filter, etc. So that's acceptable.

Wait, but in the split, the closure is taking a char, and checking if it's not alphanumeric. So the split is done on each occurrence of a non-alphanumeric character. So that's correct.

So this should handle all the cases.

Testing an example:

For text "Hello, hello! World.", the words are ["Hello", "hello", "World"], which after to_lowercase becomes ["hello", "hello", "world"], counts are hello: 2, world: 1. Then sorted by count descending, then word ascending. So the result is [("hello", 2), ("world", 1)].

Another example: "a a a b". Split into ["a", "a", "a", "b"], counts are a:3, b:1. Sorted as [("a", 3), ("b", 1)].

Another case: "A a a B" would split into ["A", "a", "a", "B"], converted to lowercase: ["a", "a", "a", "b"], counts a:3, b:1. So sorted correctly.

So this code should work.

Now, the code uses the standard library, and no main function. So the code is correct.
</think>

```rust
use std::collections::HashMap;

pub fn word_freq(text: &str) -> Vec<(String, usize)> {
    let words = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| !s.is_empty());

    let mut counts = HashMap::new();
    for word in words {
        let lower = word.to_lowercase();
        *counts.entry(lower).or_insert(0) += 1;
    }

    let mut result: Vec<_> = counts.into_iter().collect();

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