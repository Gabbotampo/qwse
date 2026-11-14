<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return the compressed string. The problem says that each maximal run of the same character is replaced by the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is an empty string, the output should be empty. Oh right, and if the input is null, we have to throw an IllegalArgumentException. So I need to check for null at the beginning.

Let me outline the steps:

1. Check if the input string is null. If yes, throw IllegalArgumentException.
2. If the string is empty, return empty string.
3. Otherwise, process each character, count consecutive occurrences, and build the result.

How to process the string? Let's think about iterating through each character and keeping track of the current character and its count.

Let me think of variables. Maybe have a loop that goes through each character in the string. Let's have a currentChar variable, and a count. Then, for each character in the string:

- If it's the same as currentChar, increment count.
- Else, append the currentChar and count to the result, then reset currentChar and count.

Wait, but we need to handle the last run. So after the loop ends, we need to add the last currentChar and count.

So, let's initialize currentChar as the first character, count as 1. Then loop from index 1 to the end.

But what if the string is empty? Well, we already handled that case before.

So steps:

Check for null and empty.

Else:

Initialize a StringBuilder for the result.

currentChar = s.charAt(0), count = 1.

Then loop from i=1 to s.length()-1:

for (int i = 1; i < s.length(); i++) {
    char current = s.charAt(i);
    if (current == currentChar) {
        count++;
    } else {
        append currentChar and count to result.
        currentChar = current;
        count = 1;
    }
}

After the loop ends, append the last currentChar and count.

Then return the result.toString().

Wait, but what if the string is length 0? Well, handled earlier.

So, code steps:

public static String compress(String s) {
    if (s == null) {
        throw new IllegalArgumentException("Input string cannot be null");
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
    // Append the last run
    result.append(currentChar).append(count);
    return result.toString();
}

Wait, but let's test this with the example "aaabcc".

Processing:

Initial currentChar is 'a', count 1.

i=1: 'a' again, count becomes 2.

i=2: 'a' again, count 3.

i=3: 'b' different. Append 'a3' to result. currentChar is 'b', count 1.

i=4: 'c' different. Append 'b1'. currentChar 'c', count 1.

i=5: 'c' again, count 2.

Loop ends. Append 'c2'. So result is a3b1c2. Which is correct.

Another test case: "a" would return "a1".

What about "aaaaa"? It would return "a5".

Another case: empty string returns empty. Null throws exception.

Yes. That seems right.

But wait, what about if the string is all same characters? Like "aaaaa", then the code would append the last run, which is correct.

What about if the string is length 1? Like "a" → returns "a1".

Yes.

But what about the case where the string is empty? Well, the code returns "".

So that's handled.

Now, what about the case where the input is null? The code checks for that first.

So that's all. So the code should work.

Now, write the code in Java.

The class is called Solution. The method is public static String compress(String s).

So the code would be:

public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException("Input string cannot be null");
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char currentChar = s.charAt(0);
        int count = 1;
        for (int i = 1;  i < s.length(); i++) {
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

Wait, but what if the string is empty? The first check returns "".

Yes.

Testing the example, "aaabcc" → "a3b1c2".

Yes.

Another test case: "aabbaa" → "a2b2a2".

Yes.

So that should be correct.

I think that's the correct code.
</think>

```java
public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException("Input string cannot be null");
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