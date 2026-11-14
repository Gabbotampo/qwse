<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let's think about how to approach this.

First, the method compress takes a String s. The first thing is to check if s is null. If it is, throw an IllegalArgumentException. So I'll start with that check.

Then, for the empty string, return an empty string. That's covered by the method's return.

Now, how to process the string. Let's think about iterating through each character and tracking the current run.

Initialize variables: previous character, count. Start with the first character, count 1. Then loop from the second character onwards.

For each character in the string:
- if it's the same as previous, increment count.
- else, append the previous character and count to the result, then reset previous to current, count to 1.

After the loop ends, don't forget to add the last run.

Now, handle the case where the string is empty. But the initial check for null handles that, and if the string is empty, return "".

Now, code steps:

Initialize a StringBuilder to build the result.

Check if s is null: throw exception.

If s is empty, return "".

Else, initialize prevChar as s.charAt(0), count = 1.

Loop from i=1 to s.length() - 1:

currentChar = s.charAt(i)

if currentChar == prevChar: count++
else:
   append prevChar and count to result
   prevChar = currentChar
   count = 1

After loop ends, append the last prevChar and count.

Return the result.toString().

Edge cases: when the string has all same characters, like "aaaaa" becomes "a5".

Also, handle runs longer than 9, like "aaaaaaaaaaaa" becomes "a12".

Test case: "aaabcc" becomes "a3b1c2".

Now, code:

public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException();
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char prevChar = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char currentChar = s.charAt(i);
            if (currentChar == prevChar) {
                count++;
            } else {
                result.append(prevChar).append(count);
                prevChar = currentChar;
                count = 1;
            }
        }
        // Append the last run
        result.append(prevChar).append(count);
        return result.toString();
    }
}

Wait, what if the string is length 1? Like "a". Then the loop doesn't run, and after the loop, append prevChar and count (which is 1), so returns "a1". Which is correct.

Yes. So that should handle all cases.

Test case for "a": returns "a1".

Another test case: "aaaabbb" becomes "a4b3".

Yes.

Now, check for null input: compress(null) throws IllegalArgumentException.

Empty string returns "".

Looks good.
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
        char prevChar = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char currentChar = s.charAt(i);
            if (currentChar == prevChar) {
                count++;
            } else {
                result.append(prevChar).append(count);
                prevChar = currentChar;
                count = 1;
            }
        }
        result.append(prevChar).append(count);
        return result.toString();
    }
}
```