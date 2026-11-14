<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return the compressed string. The requirements say that each maximal run of the same character is replaced by the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is an empty string, return an empty string. Oh right, and if the input is null, we have to throw an IllegalArgumentException. So I need to check for null first.

Let me outline the steps:

1. Check if the input string is null. If yes, throw IllegalArgumentException.
2. If the string is empty, return empty string.
3. Otherwise, process each character, count consecutive runs, and build the result.

How to process the string? Let's think about iterating through each character and keeping track of the current character and its count.

Initialize a result string. Let's start with the first character. Then for each subsequent character, check if it's the same as the previous. If so, increment the count. Otherwise, append the current character and count to the result, then reset the current character and count.

Wait, but we need to handle the case where the entire string is a single run. For example, "aaaaa" should become "a5".

So here's a plan:

Initialize variables:
- currentChar as the first character of the string.
- count as 1.
- result as an empty string.

Then loop from the second character to the end of the string. For each character:
- if it's the same as currentChar, increment count.
- else, append currentChar and count to result, then set currentChar to this new character, reset count to 1.

After the loop ends, we need to append the last currentChar and count to the result.

Wait, but what if the string is empty? Well, we already handled that case before starting the loop.

Let me think about the code structure.

First, check for null. Then check if the string is empty. Then process.

So code steps:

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
        char c = s.charAt(i);
        if (c == currentChar) {
            count++;
        } else {
            result.append(currentChar).append(count);
            currentChar = c;
            count = 1;
        }
    }
    // After loop, append the last character and count
    result.append(currentChar).append(count);

    return result.toString();
}

Wait, but what if the string is empty? Well, the first check returns empty string. So that's handled.

Let me test some examples.

Test case 1: "aaabcc" → a3b1c2.

Let's simulate:

s is "aaabcc".

currentChar is 'a', count 1.

i=1: 'a' same as current, count becomes 2.

i=2: 'a' same, count 3.

i=3: 'b' different. Append 'a3' to result. Now currentChar is 'b', count 1.

i=4: 'c' different. Append 'b1' → result is "a3b1". currentChar is 'c', count 1.

i=5: 'c' same, count becomes 2.

Loop ends. Append 'c2' → result is "a3b1c2". Correct.

Another test case: "a" → returns "a1".

Another test case: "aaaaa" → "a5".

Another test case: empty string returns "".

What about "aabbaa"? Let's see:

Original string is a a b b a a.

Processing:

currentChar is 'a', count 1.

i=1: same, count 2.

i=2: 'b' different. append 'a2' → result is "a2". currentChar is 'b', count 1.

i=3: 'b' same, count 2.

i=4: 'a' different. append 'b2' → result is "a2b2". currentChar is 'a', count 1.

i=5: 'a' same, count 2. Loop ends. Append 'a2' → result is "a2b2a2".

Which is correct.

Now, what about the case where the run is longer than 9? Like "aaaaaaaaaaaa" (12 a's). The code would append "a12", which is correct.

Now, what about null input? The code throws IllegalArgumentException.

So that should handle all cases.

Now, code structure: the method is static, returns String. The code uses a StringBuilder for efficiency, which is better than concatenating strings repeatedly.

So the code should be correct.

Now, write the code as per the problem statement. The class is called Solution, and the method is compress.

So the complete code would be:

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

Wait, but what about the case where the string is empty? The first check returns "", which is correct.

Yes. So that's the code. Let me check for possible errors.

What if the string is length 1? Like "a". Then the loop doesn't run. After the loop, append currentChar and count (1). So returns "a1", which is correct.

Yes.

Another edge case: "ab" → "a1b1".

Yes.

So this code should work.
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