<think>
Okay, I need to write a Java class called Solution with a method compress that does run-length encoding. Let's think about how to approach this.

First, the method must take a string s and return the compressed string. The requirements are: each maximal run of the same character becomes the character followed by the run length. Also, if the input is null, throw IllegalArgumentException. And empty string returns empty.

So, first, check if s is null. If it is, throw the exception. Then, handle the empty string case, return "".

Now, for the compression part. Let's think about processing each character and tracking the current run.

Initialize variables: previous character, count. Start with the first character, count = 1. Then iterate from the second character onwards.

For each character in the string:
- if it's the same as previous, increment count.
- else, append the previous character and count to the result, then reset previous to current, count to 1.

After the loop ends, don't forget to add the last run.

For example, for "aaabcc":
- process 'a's: count becomes 3, then next is 'b', so add 'a3', then 'b' count 1, then 'c' count 2. So result is a3b1c2.

Edge cases: empty string, single character, runs longer than 9.

Now, handling the empty string: if s is empty, return "".

Now, code steps:

Initialize a result StringBuilder.

Check if s is null: throw exception.

if s is empty, return "".

Initialize prevChar as s.charAt(0), count = 1.

Loop from index 1 to s.length() - 1:

for (int i = 1; i < s.length(); i++) {
    char current = s.charAt(i);
    if (current == prevChar) {
        count++;
    } else {
        append prevChar and count to result.
        prevChar = current;
        count = 1;
    }
}
After loop, append the last prevChar and count.

Then return the result.toString().

But need to handle the case where the string is length 0, which is handled by the empty check.

Now, code:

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
        char current = s.charAt(i);
        if (current == prevChar) {
            count++;
        } else {
            result.append(prevChar).append(count);
            prevChar = current;
            count = 1;
        }
    }
    // Add the last run
    result.append(prevChar).append(count);
    return result.toString();
}

Wait, what if the string is length 1? Like "a". Then the loop doesn't run, and after the loop, append prevChar and count (1). So result is "a1", which is correct.

Testing the example "aaabcc" -> a3b1c2. Let's see:

Loop steps:

i=1: current is a, same as prev (a). count becomes 2.

i=2: same, count 3.

i=3: current is b. different. append a3. prev is b, count 1.

i=4: current c. append b1. prev c, count 1.

i=5: current c. count 2.

Loop ends. append c2. So result is a3b1c2. Correct.

Another test case: "aaaaaaaaaaaa" (12 a's). The code would append a12. Correct.

What about empty string? returns "".

Null input throws exception.

Looks good. Now, code.

Now, check for the case where the string is all same characters. Like "aaaaa" becomes "a5".

Yes.

Now, code should be correct. Now, write the class.

The class is called Solution, and the method is public static String compress(String s).

So the code:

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
            char current = s.charAt(i);
            if (current == prevChar) {
                count++;
            } else {
                result.append(prevChar).append(count);
                prevChar = current;
                count = 1;
            }
        }
        result.append(prevChar).append(count);
        return result.toString();
    }
}

Yes, that should work. Now, check for the empty string. If s is empty, returns "".

Null input throws exception.

Yes. Looks good.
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
            char current = s.charAt(i);
            if (current == prevChar) {
                count++;
            } else {
                result.append(prevChar).append(count);
                prevChar = current;
                count = 1;
            }
        }
        result.append(prevChar).append(count);
        return result.toString();
    }
}
```