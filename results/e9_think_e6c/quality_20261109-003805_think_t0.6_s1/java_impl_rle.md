<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return a compressed string. The input can't be null, so I should check for that and throw an IllegalArgumentException if it is. Oh right, the user said to throw that exception for null inputs.

So the first step is to check if s is null. If it is, throw the exception. Then, process the string.

Now, how to do run-length encoding. For each group of consecutive same characters, we need to replace them with the character followed by the count. For example, "aaabcc" becomes "a3b1c2".

Let me think about the steps. I'll need to iterate through the string, track the current character and its count. When the next character is different, we add the current character and count to the result, then reset the current character and count.

So, let's think about initializing variables. Let's have a StringBuilder to build the result. Then, currentChar is the first character, and count starts at 1. Then loop from the second character onwards.

Wait, but what if the input is empty? Like the example where "" becomes ""? So, if the input is empty, return empty string.

So the steps:

- Check if s is null, throw exception.
- If s is empty, return empty string.
- Initialize a StringBuilder.
- Initialize currentChar as the first character, count as 1.
- Loop from index 1 to end of string:
   - if current character equals previous, increment count.
   - else, append currentChar and count to the StringBuilder, then set currentChar to new character, count to 1.
- After loop ends, append the last currentChar and count.
- Return the StringBuilder as string.

Wait, but what if the input is empty? Well, the code would handle that. For example, if s is empty, the loop doesn't run, and the code appends currentChar and count. But since currentChar is not initialized, that would be a problem. So, need to handle the case when the string is empty.

So, let's structure the code:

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
        char nextChar = s.charAt(i);
        if (nextChar == currentChar) {
            count++;
        } else {
            result.append(currentChar).append(count);
            currentChar = nextChar;
            count = 1;
        }
    }
    // After loop, append the last character and count
    result.append(currentChar).append(count);
    return result.toString();
}

Wait, but what if the string is empty? The first check returns empty string. So that's handled.

Let me test some examples.

Test case 1: "aaabcc" → "a3b1c2".

Let's see:

Loop starts with i=1. currentChar is 'a', count=1.

i=1: nextChar is 'a' → same as currentChar, count becomes 2.

i=2: nextChar 'a' again, count 3.

i=3: nextChar 'b' → different. So append 'a3' to result. Then currentChar is 'b', count 1.

i=4: nextChar 'c' → different. Append 'b1' → result is 'a3b1'. currentChar is 'c', count 1.

i=5: nextChar 'c' → same, count becomes 2.

Loop ends. Then append 'c2' → result is 'a3b1c2' which is correct.

Another test case: "a" → returns "a1".

Another case: "aaaaa" → "a5".

Another case: empty string → returns "".

What about "aabbaa"? Let's see:

Original string is a a b b a a.

Loop:

i=1: same as currentChar (a), count 2.

i=2: char is b. Different. Append a2. currentChar is b, count 1.

i=3: same as currentChar (b), count 2.

i=4: char is a. Different. Append b2. currentChar is a, count 1.

i=5: char is a. count 2.

Loop ends. Append a2. So result is a2b2a2 → which is correct.

So that seems to work.

Now, what about the case where the run is longer than 9? Like "aaaaaaaaaaaa" (12 a's). The code would append 'a12', which is correct.

Now, check for null input. For example, if s is null, the first check throws the exception.

So that's all. Now, code.

Wait, the code needs to be in a class called Solution. So the code would be:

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
        for (int i = 1; to s.length() -1; i++) {
            char nextChar = s.charAt(i);
            if (nextChar == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = nextChar;
                count = 1;
            }
        }
        result.append(currentChar).append(count);
        return result.toString();
    }
}

Wait, in the loop, the for loop should be from i = 1 to s.length() - 1. Wait, the loop is for (int i = 1; i < s.length(); i++) — yes. Because s.length() is the number of characters, indexes 0 to length-1. So when i is 1, it's the second character. So the loop runs for i from 1 to s.length() -1. So the loop condition is i < s.length().

Yes, that's correct.

So that's the code. Now, check for edge cases.

Another edge case: input is "a", returns "a1".

Another edge case: input is "aaaaa", returns "a5".

Another case: input is "ab", returns "a1b1".

So that's correct.

Now, code.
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
            char nextChar = s.charAt(i);
            if (nextChar == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = nextChar;
                count = 1;
            }
        }
        result.append(currentChar).append(count);
        return result.toString();
    }
}
```