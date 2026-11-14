<think>
Okay, I need to write a Java class called Solution with a compress method that does run-length encoding. Let's think about how to approach this.

First, the method compress takes a String s. The requirements say to handle runs of the same character, replacing them with the character followed by the count. Also, if the input is null, throw IllegalArgumentException. And empty string returns empty.

So, first step: check if s is null. If it is, throw the exception.

Then, process the string. Let's think about how to track the runs. We can iterate through each character in the string, keeping track of the current character and its count.

Initialize variables: currentChar as the first character, count as 1. Then loop from the second character to the end.

For each next character:
- if it's the same as currentChar, increment count.
- else, append currentChar and count to the result, then reset currentChar to this new character, count to 1.

Don't forget to append the last run after the loop ends.

Edge cases: empty string returns empty. If the input is a single character, like "a", it becomes "a1".

What about runs longer than 9? Like "aaaaaaaaaaaa" becomes "a12". The code should handle counts as numbers, so when we append the count, it's just the integer as a string.

So, the steps:

1. Check if s is null. If yes, throw IllegalArgumentException.

2. If the string is empty, return empty string.

3. Initialize result as a StringBuilder.

4. Initialize currentChar as the first character, count as 1.

5. Loop from index 1 to s.length() - 1:

   a. For each char at i:
      - if same as currentChar, count +=1
      - else:
         - append currentChar + count to result
         - set currentChar to s[i], count = 1

6. After loop ends, append the last currentChar and count.

7. Return the result.toString().

Now, code structure.

In Java, the method is public static String compress(String s).

Handle null first:

if (s == null) {
    throw new IllegalArgumentException();
}

if (s.isEmpty()) {
    return "";
}

Then, create a StringBuilder.

Initialize currentChar as s.charAt(0), count = 1.

Loop from i=1 to s.length() - 1:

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

After loop, append the last currentChar and count.

Then return result.toString();

Wait, but what if the string is empty? The first check handles that.

Testing some examples:

For "aaabcc":

Process:

i=0: currentChar is 'a', count 1.

i=1: same, count 2.

i=2: same, count 3.

i=3: 'b' different. append 'a3', currentChar is 'b', count 1.

i=4: 'c' different. append 'b1', currentChar 'c', count 1.

i=5: 'c' same, count 2.

Loop ends. Append 'c2'. Result is a3b1c2. Correct.

Another example: "a" returns "a1".

Another case: "aaaaa" becomes "a5".

What about empty string? returns "".

Null input throws exception.

Looks good.

Now code:

Implementing that.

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
}

Wait, what about when the string is empty? The first check returns "".

Yes.

Testing for s = "", returns "".

For s = "a", returns "a1".

Yes.

What about runs longer than 9? Like "aaaaaaaaaaaa" (12 a's). The code appends count as 12, which is correct.

Looks good.

So that's the code.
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