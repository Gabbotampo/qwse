<think>
Okay, I need to write a Java class called Solution with a method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return the compressed string. The examples given are like "aaabcc" becomes "a3b1c2". Also, if the input is empty, return an empty string. Oh right, and if the input is null, throw an IllegalArgumentException. So I need to check for null at the beginning.

Let me outline the steps. For the input string, I need to iterate through each character and track the current run. So, for example, if the string is "aaabcc", the first three 'a's would be a run of 3, then 'b' is a run of 1, then 'cc' is a run of 2.

So, how to track this? Maybe using a loop where I keep track of the current character and its count. Let's think about initializing variables. Let's say currentChar is the first character, count starts at 1. Then for each subsequent character, if it's the same as currentChar, increment count. Otherwise, append the currentChar and count to the result string, then reset currentChar and count.

But I need to handle the case where the string is empty. So first, check if s is null, throw exception. Then if s is empty, return empty string.

Wait, what about when the string is length 1? Like "a" would become "a1".

So, the steps would be:

- Check if s is null: throw IllegalArgumentException.
- If s is empty, return "".
- Initialize a result StringBuilder.
- Iterate through each character in the string:
   - For the first character, set currentChar to it, count to 1.
   - For each next character:
      - if same as currentChar, increment count.
      - else, append currentChar and count to result, then set currentChar to this new char, count to 1.
- After the loop ends, append the last currentChar and count to the result.
- Return the result as a string.

But wait, what about when the input is empty? Like the case where s is ""? That's handled by the second condition.

Let me think about the code structure.

In Java, the method is public static String compress(String s). So:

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
        // After loop, append the last character and count
        result.append(currentChar).append(count);
        return result.toString();
    }
}

Wait, but what if the string is empty? Like, the first check is for s.isEmpty(), which returns "".

Testing the example "aaabcc". Let's see:

The loop starts at i=1. The first character is 'a', count is 1. Then i=1, nextChar is 'a', so count becomes 2. i=2, nextChar is 'a' again, count 3. i=3, nextChar is 'b' which is different. So append 'a3' to result. Then currentChar is 'b', count 1. Then i=4, nextChar is 'c' (since s is "aaabcc", indexes 0-5. i=3 is 'b', i=4 is 'c', i=5 is 'c'. So at i=4, nextChar is 'c' which is different from 'b', so append 'b1' to result. Then currentChar is 'c', count=1. Then i=5, nextChar is 'c', count becomes 2. Loop ends. Then append 'c2'. So the result is a3b1c2, which is correct.

Another example: "a" would return "a1".

What about "aaaaa"? The code would append 'a5'.

What about empty string? Returns "".

What about null? Throws exception.

That seems correct.

But wait, what if the string is length zero? The code returns empty string. Which is correct.

I think that's all. So the code should work. Let me check for possible errors.

What if the string is "aabbaa"? Let's see:

The first two a's: count 2. Then 'b's: count 2. Then 'a's: count 2. So the output is a2b2a2.

Yes.

Another case: "ab" becomes "a1b1".

Yes.

So the code seems correct. Now, implement that in Java.

Also, note that the problem says runs can be longer than 9, which is handled since the count is just appended as a number.

So the code should work. Now, write the complete class.

The code should be in a class named Solution, with the method compress. Also, no main method.

So the code would be:

public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException("Null input");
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

Yes, that's the code. Let me check for possible errors. For example, when the string is of length 1, the loop doesn't run, and after the loop, appends the currentChar and count (which is 1). So returns the correct value.

Another test case: "aaaaabbb" becomes "a5b3".

Yes.

So this should be correct.
</think>

```java
public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException("Null input");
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