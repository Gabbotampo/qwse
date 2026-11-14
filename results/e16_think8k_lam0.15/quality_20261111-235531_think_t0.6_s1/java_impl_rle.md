<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method should take a String s and return the compressed version. The problem says that each maximal run of the same character becomes the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is empty, return an empty string. Oh, and if the input is null, throw an IllegalArgumentException.

So, first step: check if the input is null. If it is, throw the exception. Then handle the empty string case. But wait, the empty string would return "", which is straightforward.

Now, for the compression part. I need to iterate through the string, track the current character and its count. Let me think about how to do that.

Initialize a StringBuilder to build the result. Then, loop through each character in the string. For each character, compare it with the previous one. If it's the same as the current character, increment the count. Otherwise, append the previous character and its count to the result, then reset the current character and count.

Wait, but I need to handle the case where the string is not empty. So, maybe start with the first character, set currentChar to s.charAt(0), count to 1. Then loop from index 1 to the end.

For example, for "aaabcc":
- Start with currentChar 'a', count 1.
- Next character is 'a', so count becomes 2.
- Next is 'a' again, count 3.
- Next is 'b', different from 'a'. So append 'a3' to result. Then currentChar becomes 'b', count 1.
- Next character is 'c', different from 'b'. Append 'b1', currentChar becomes 'c', count 1.
- Next character is 'c', count becomes 2. End of string, append 'c2'.

So the result is a3b1c2.

But what if the string is empty? Well, the initial check would handle that. So in the code, first check if s is null, throw exception. Then if s is empty, return "".

Now, code steps:

Initialize a StringBuilder.

If the string is empty, return "".

Else, initialize currentChar as the first character, count as 1.

Loop from index 1 to s.length() - 1:

For each character at index i:

if s.charAt(i) == currentChar, increment count.

else:

append currentChar and count to the StringBuilder.

set currentChar to s.charAt(i), reset count to 1.

After the loop ends, append the last currentChar and count.

Then return the StringBuilder.toString().

Wait, but what about the case when the string has only one character? Like "a". Then, after the loop, we need to append 'a1'.

Yes. So that's covered.

Now, code structure.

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
            if (s.charAt(i) == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = s.charAt(i);
                count = 1;
            }
        }
        // Append the last character and count
        result.append(currentChar).append(count);
        return result.toString();
    }
}

Wait, but what if the input is "aaaabbbb"? Then the code would process each run correctly.

Testing the example "aaabcc" gives a3b1c2. That's correct.

What about runs longer than 9? Like "aaaaaaaaaaaa" (12 a's). Then the code appends 'a12', which is correct.

Now, check for empty string: returns "".

Null input throws exception.

But what about a single character? Like "a" becomes "a1".

Yes.

But wait, what if the input is "aabbaa"? Let's see:

Loop steps:

i=1: 'a' == 'a', count becomes 2.

i=2: 'b' != 'a', append 'a2', currentChar becomes 'b', count=1.

i=3: 'b' == 'b', count=2.

i=4: 'a' != 'b', append 'b2', currentChar becomes 'a', count=1.

i=5: 'a' == 'a', count=2.

Loop ends, append 'a2'. So result is a2b2a2. Which is correct.

Yes.

So this code should work.

But wait, what about the case when the string is empty? The code checks if s.isEmpty() returns "".

Yes.

So the code seems correct. Now, write the code as per the problem statement.

Make sure to have exactly one fenced code block with the complete code, no main method.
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
            if (s.charAt(i) == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = s.charAt(i);
                count = 1;
            }
        }
        result.append(currentChar).append(count);
        return result.toString();
    }
}
```