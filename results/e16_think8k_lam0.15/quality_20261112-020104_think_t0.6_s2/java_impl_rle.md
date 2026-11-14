<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method should take a String s. Oh right, and if s is null, I have to throw an IllegalArgumentException. So the first thing in the method is to check if s is null. If it is, throw that exception.

Now, the input string could be empty, like the example says, and in that case, return an empty string. So I need to handle that case too.

For the run-length encoding part: iterate through the string, track the current character and its count. When the next character is different, append the current character and count to the result, then reset the current character and count.

Let me outline the steps:

Initialize a StringBuilder to build the result.

If the string is empty, return empty.

Otherwise, start with the first character. Initialize currentChar as s.charAt(0), count as 1.

Then loop from index 1 to the end of the string:

For each character at index i:

If it's the same as currentChar, increment count.

Else, append currentChar and count to the StringBuilder, then set currentChar to this new character, reset count to 1.

After the loop ends, don't forget to append the last currentChar and count.

Wait, yes. Because the loop only processes when the next character is different. So after processing all characters, the last run hasn't been added yet.

So after the loop, add the currentChar and count.

Now, how to handle the count? For example, if the count is 1, we need to output "b1" for a single occurrence. So even if the count is 1, we have to include it.

So for each run, append the character followed by the count as a string.

Now, let's think about edge cases. Like when the string is all the same character, like "aaaaa". Then the result should be "a5".

Another case: empty string returns empty. Null throws exception.

What about single character? Like "a" becomes "a1".

So the code steps:

Check for null, throw exception.

If the string is empty, return empty.

Else:

Initialize currentChar as first character, count = 1.

Loop from index 1 to s.length() - 1:

Compare each character with currentChar.

If same, increment count.

Else:

Append currentChar and count to result.

Set currentChar to current character, reset count to 1.

After loop, append the last currentChar and count.

Return the result as a string.

Now, implement this in Java.

So the code structure:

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
        // Append the last run
        result.append(currentChar).append(count);
        return result.toString();
    }
}

Wait, but what if the input is "aaabcc"? Let's test:

First character 'a', count 1.

i=1: 'a' again, count becomes 2.

i=2: 'a' again, count 3.

i=3: 'b' different. Append 'a3', currentChar becomes 'b', count 1.

i=4: 'c' different. Append 'b1', currentChar becomes 'c', count 1.

i=5: 'c' again, count becomes 2.

Loop ends. Append 'c2'. So total is a3b1c2. Which matches the example.

Another example: "aaaaaaaaaaaa" (12 a's). The code would append 'a12'.

Yes.

What about empty string? The code returns empty.

Null input throws exception.

What about a single character? Like "a" returns "a1".

Yes.

So this code should work.

I think that's all. Now write the code in the required format.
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