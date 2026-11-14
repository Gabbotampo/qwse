<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return the compressed string. The rules are that each maximal run of the same character is replaced by the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is empty, return an empty string. Oh, and I have to throw an IllegalArgumentException if the input is null.

So, first, I should check if the input is null. If it is, throw the exception. Then, handle the empty string case, which is straightforward.

Now, for the compression part. I need to iterate through the string, track the current character and its count. Let me think about the steps:

Initialize a StringBuilder to build the result. Then, loop through each character in the string. For each character, check if it's the same as the previous one. If it is, increment the count. Otherwise, append the previous character and its count to the result, then reset the current character and count.

Wait, but I need to handle the case where the string is empty. So after processing, I need to append the last character and its count if there was any.

Let me outline the steps:

1. Check if s is null, throw exception.
2. If s is empty, return empty string.
3. Initialize variables: currentChar as the first character, count as 1.
4. Loop from the second character to the end:
   a. If currentChar equals the current character, increment count.
   b. Else, append currentChar and count to the result, then set currentChar to the current character, reset count to 1.
5. After the loop, append the last currentChar and count.
6. Return the result as a string.

But wait, what if the string is of length 1? Then the loop doesn't run, and we append the single character with count 1. Which is correct.

Let me test this logic with some examples.

Example 1: "aaabcc"
- currentChar is 'a', count 1.
- Next character is 'a', count becomes 2, then 3.
- Next is 'b', different. So append 'a3', currentChar becomes 'b', count 1.
- Then 'c' comes, append 'b1', currentChar 'c', count 1.
- Then next 'c', count becomes 2.
- Loop ends. Append 'c2'. Result is a3b1c2. Correct.

Another example: "a" → "a1". Correct.

What about "aaaaa"? Should be "a5". Yes.

What about "aabbaa"? The runs are aa, bb, aa. So "a2b2a2". Correct.

Now, handling the null case. So in the method, first check if s is null, throw IllegalArgumentException.

Now, code structure:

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
        // Append the last character and count
        result.append(currentChar).append(count);
        return result.toString();
    }
}

Wait, but what if the input is empty? The code checks for s.isEmpty() and returns empty string. That's correct.

Testing the case where the string is empty, returns empty. For null, throws exception.

What about runs longer than 9? Like "aaaaaaaaaaaa" (12 a's). The code appends "a12", which is correct.

But wait, the code appends the count as an integer. So for count 12, it's "12", which is correct.

Yes. So this should handle all cases.

Now, I need to make sure that the code is correctly formatted. Also, the problem says not to write a main method, which is fine.

So the complete code is as above. Let me write it in a fenced code block.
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