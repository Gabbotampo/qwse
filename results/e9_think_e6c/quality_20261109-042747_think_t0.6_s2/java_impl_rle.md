<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let's think about how to approach this.

First, the method must take a String s and return a compressed string. The rules are that each maximal run of the same character is replaced by the character followed by the count. For example, "aaabcc" becomes "a3b1c2". Also, runs can be longer than 9, so we need to handle numbers with two digits. Also, if the input is null, we should throw an IllegalArgumentException. And the empty string returns an empty string.

So, the steps I need to take:

1. Check if the input is null. If so, throw an exception.
2. Handle the empty string case. If s is empty, return empty.
3. Iterate through the string, tracking the current character and its count.
4. When the next character is different, append the current character and count to the result.
5. Also, handle the case where the string ends, so after the loop, we need to process the last run.

Let's think about the details. For example, for the string "a", the output is "a1".

Let me think about the loop. Let's have a loop variable i starting at 0. We can track currentChar and currentCount.

Initialize currentChar as the first character, currentCount as 1. Then for each next character:

If the next character is same as currentChar, increment currentCount.
Else, append currentChar and currentCount to the result, then set currentChar to the new character, currentCount to 1.

Wait, but how to handle the loop? Let's see:

Initialize result as a StringBuilder. Then loop from i=1 to s.length()-1:

Wait, maybe better to loop through each character, and for each step, check if the current character is same as previous. So, perhaps:

Initialize currentChar as s.charAt(0), count as 1. Then loop from i=1 to s.length() - 1:

for (int i = 1; i < s.length(); i++) {
    if (s.charAt(i) == currentChar) {
        count++;
    } else {
        append currentChar and count to result
        currentChar = s.charAt(i)
        count = 1
    }
}

But after the loop ends, we need to append the last run.

So, after the loop, we have to add the currentChar and count.

So, the steps are:

- Check for null and empty string.
- Initialize result as new StringBuilder.
- Initialize currentChar and count.
- Loop through the string, updating currentChar and count.
- After loop, add the last run.
- Return the result.toString().

Now, handling the edge cases:

For empty string, return empty. For a single character, return that character followed by 1.

Let me test with the example "aaabcc".

The loop would start with currentChar = 'a', count = 1. Then i=1, which is 'a' again, count becomes 2. i=2, 'a' again, count 3. Then i=3, which is 'b' (since the original string is "aaabcc", so index 3 is 'b'). So, append 'a3' to result. Then currentChar is 'b', count=1. Then i=4 is 'c', so append 'b1', currentChar 'c', count=1. Then i=5 is 'c' again, count becomes 2. Loop ends. Then append 'c2'. So the result is a3b1c2. Which matches the example.

Another example: "aaaaaaaaaaaa" (12 a's). The output should be "a12".

Now, for the code:

First, check if s is null. So:

if (s == null) {
    throw new IllegalArgumentException();
}

Then, if s is empty, return empty string.

if (s.isEmpty()) {
    return "";
}

Then, initialize the result as a StringBuilder.

StringBuilder result = new StringBuilder();

currentChar is s.charAt(0), count is 1.

Loop from i=1 to s.length()-1:

for (int i = 1; i < s.length(); i++) {
    char current = s.charAt(i);
    if (current == currentChar) {
        count++;
    } else {
        result.append(currentChar).append(count);
        currentChar = current;
        count = 1;
    }
}

After loop, append the last run.

result.append(currentChar).append(count);

Then return result.toString();

Wait, but what if the string is empty? Well, the code handles that in the first check.

So putting it all together.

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

Wait, but what if the string is empty? Well, the code checks for that and returns empty. So for example, if the input is "", returns "".

Testing with "a", returns "a1".

Testing with "aaabcc" returns "a3b1c2".

Another case: "aaaaa" (5 a's) becomes "a5".

Another case: "a" returns "a1".

Another case: "ab" becomes "a1b1".

What about "aaaabbb" → "a4b3".

Yes.

Now, check for the case where the run is longer than 9. Like "aaaaaaaaaaaa" (12 a's) → "a12".

Yes, the code appends count as 12, which is correct.

So the code should handle all these cases.

Now, check for the null input. For example, if s is null, it throws IllegalArgumentException.

So that's correct.

Now, what about the empty string? The code returns "".

Yes.

So this should work.

Now, write the code as a Java class Solution with the method compress.

Make sure to not have a main method.

Yes.

So the code should be as written.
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
            char nextChar = s.charAt(i);
            if (nextChar == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                current, currentChar = nextChar;
                count = 1;
            }
        }
        result.append(currentChar).append(count);
        return result.toString();
    }
}
```