<think>
Okay, I need to write a Java class called Solution with a method compress that does run-length encoding. Let me think about how to approach this.

First, the method should take a string s and return the compressed version. The rules are that each maximal run of the same character is replaced by the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is empty, return an empty string. And if the input is null, throw an IllegalArgumentException.

So, I need to handle null inputs first. So the first thing in the method is to check if s is null. If it is, throw the exception.

Then, for the compression part. Let's think about how to process the string. I'll need to iterate through the characters and count consecutive duplicates.

Let me outline the steps:

1. Check if s is null. If yes, throw exception.
2. If the string is empty, return empty string.
3. Initialize variables to keep track of the current character and its count.
4. Iterate through each character in the string:
   a. If the current character is the same as the previous, increment the count.
   b. Else, append the previous character and count to the result, then reset current character and count.
5. After the loop ends, don't forget to add the last character and count.
6. Return the result string.

Wait, but how to handle the initial case? Let's say the string is not empty. So, I can start by setting the current character as the first character, count as 1. Then loop from the second character onwards.

For example, for "aaabcc":
- Start with currentChar = 'a', count = 1.
- Next character is 'a', so count becomes 2, then 3.
- Next is 'b', which is different. So append 'a3' to result. Then currentChar is 'b', count 1.
- Then 'c' comes, so append 'b1', then currentChar is 'c', count 1.
- Then next character is 'c', so count becomes 2.
- End of loop, append 'c2'.

So the result is a3b1c2.

Now, what about edge cases?

- Empty string: return "".
- Single character: like "a" becomes "a1".
- All same characters: like "aaaaa" becomes "a5".
- Null input: throw exception.

Also, runs can be longer than 9, like "aaaaaaaaaaaa" becomes "a12".

Now, implementing this in Java.

Let me think about the code structure.

The method is public static String compress(String s).

First, check if s is null. So:

if (s == null) {
    throw new IllegalArgumentException();
}

Then, if s is empty, return "";

if (s.isEmpty()) {
    return "";
}

Then, initialize variables:

StringBuilder result = new StringBuilder();
char currentChar = s.charAt(0);
int count = 1;

Then loop from index 1 to s.length() - 1:

for (int i = 1; i < s.length(); i++) {
    char c = s.charAt(i);
    if (c == currentChar) {
        count++;
    } else {
        // append currentChar and count to result
        result.append(currentChar).append(count);
        currentChar = c;
        count = 1;
    }
}

After the loop, append the last currentChar and count.

result.append(currentChar).append(count);

Then return result.toString();

Wait, but what if the string is empty? We already handled that with the isEmpty check.

Testing this logic with some examples.

Test case 1: "aaabcc"

Loop steps:

i=1: 'a' == 'a', count=2
i=2: 'a' == 'a', count=3
i=3: 'b' != 'a', so append 'a3', currentChar becomes 'b', count=1
i=4: 'c' != 'b', append 'b1', currentChar becomes 'c', count=1
i=5: 'c' == 'c', count=2
Loop ends. Append 'c2'. Result is a3b1c2. Correct.

Another test case: "a" → after loop, append 'a1'. Correct.

Another case: "aaaaa" → count becomes 5, append 'a5'.

What about "ab" → 'a1b1'.

What about empty string? We return "".

What about null? Throws exception.

But wait, what if the string is length 0? The isEmpty() returns true, so returns "".

Now, code:

So the code would be:

public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException();
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char currentChar = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = c;
                count = 1;
            }
        }
        result.append(currentChar).append(count);
        return result.toString();
    }
}

Wait, but what if the string is of length 1? Like "a". Then the loop doesn't run, and after the loop, we append currentChar and count (which is 1). So result is "a1". Correct.

Another test case: "aabbaa" → "a2b2a2".

Yes.

What about "aaaaabbb" → "a5b3".

Yes.

So this seems correct.

Now, check for null. For example, compress(null) throws IllegalArgumentException. Correct.

What about if the string is "a"? It returns "a1".

Yes.

Another edge case: "a" → "a1".

Another case: "aaaaaaaab" → "a9b1".

Yes.

So the code should work.

Now, write the code in the required format. The user said to answer with exactly one fenced code block containing the complete code, nothing else.

So the code is:

```java
public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException();
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char currentChar = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = c;
                count = 1;
            }
        }
        result.append(currentChar).append(count);
        return result.toString();
    }
}
```

I think that's all. Let me check again.

Yes, this should handle all cases. The loop starts from index 1, and processes each character. The initial character is taken as the first character. The loop runs for the rest. After the loop, the last run is added. The empty string is handled. Null is checked first. So this should work.
</think>

```java
public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException();
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char currentChar = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = c;
                count = 1;
            }
        }
        result.append(currentChar).append(count);
        return result.toString();
    }
}
```