<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let's think about how to approach this.

First, the method compress takes a String s. The requirements are: each maximal run of same character becomes the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, empty string returns empty. And if the input is null, throw IllegalArgumentException.

So, first, check if s is null. If it is, throw the exception. Then process the string.

How to process the string? Let's think about iterating through each character, keeping track of the current character and its count.

Initialize a result StringBuilder. Then, iterate through the string:

- For each character, check if it's the same as the previous one. If so, increment the count. Otherwise, append the previous character and count to the result, then reset the current character and count.

But need to handle the case where the string is empty. Also, after the loop ends, we need to append the last character and count.

Let me outline steps:

1. Check if s is null. Throw IllegalArgumentException.

2. If s is empty, return empty string.

3. Initialize variables: previousChar as the first character, count as 1. Then loop from index 1 to end.

4. For each character in s starting from index 1:

   a. if current char == previousChar, increment count.

   b. else, append previousChar and count to result, then set previousChar to current, count to 1.

5. After loop ends, append the last previousChar and count.

6. Return the result as a string.

But need to handle the case where the string is empty. So, in the method:

if (s == null) throw new IllegalArgumentException();

if (s.isEmpty()) return "";

Then proceed.

Now, code structure:

public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException();
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char prev = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char curr = s.charAt(i);
            if (curr == prev) {
                count++;
            } else {
                result.append(prev).append(count);
                prev = curr;
                count = 1;
            }
        }
        // Append the last character and count
        result.append(prev).append(count);
        return result.toString();
    }
}

Wait, but what if the string is length 1? Like "a"? Then the loop doesn't run, and after the loop, append prev (a) and count 1. Which is correct.

Testing the example "aaabcc" -> a3b1c2. Let's see:

Loop steps:

i=1, char is a, same as prev (a), count becomes 2.

i=2, same, count 3.

i=3: char is b. different. append a3. prev is b, count 1.

i=4: char c. append b1. prev c, count 1.

i=5: char c. count 2.

Loop ends. Append c2. So result is a3b1c2. Correct.

Another test case: "aaaaaaaaaaaa" (12 a's). The code would count 12, so output is a12. Correct.

Edge cases:

- Empty string: returns "".

- Null input: throws exception.

What about a string with all different characters, like "abcd"? Then each character is a run of 1. So output is a1b1c1d1.

Yes.

What about a single character? "a" returns "a1".

Yes.

Now, code seems correct. Need to make sure that the method is static and in the Solution class. Also, no main method.

So the code should be:

public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException();
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char prev = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char curr = s.charAt(i);
            if (curr == prev) {
                count++;
            } else {
                result.append(prev).append(count);
                prev = curr;
                count = 1;
            }
        }
        result.append(prev).append(count);
        return result.toString();
    }
}

Yes. That should work. Now check for possible errors.

What if the string is length 0? The code returns empty string. Correct.

What about null? Throws exception. Correct.

Yes. So this should be the solution.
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
        char prev = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char curr = s.charAt(i);
            if (curr == prev) {
                count++;
            } else {
                result.append(prev).append(count);
                prev = curr;
                count = 1;
            }
        }
        result.append(prev).append(count);
        return result.toString();
    }
}
```