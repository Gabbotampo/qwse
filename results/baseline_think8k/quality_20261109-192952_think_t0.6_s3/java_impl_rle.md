<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return a compressed string. The rules are that each run of the same character is replaced by the character followed by the count. For example, "aaabcc" becomes "a3b1c2". Also, if the input is empty, return an empty string. Oh right, and we have to throw IllegalArgumentException if the input is null.

So, first, check if s is null. If it is, throw the exception. Then process the string.

How to process the string? Let's think about iterating through each character and counting consecutive occurrences.

Let me think of steps:

Initialize a result string. Maybe use a StringBuilder for efficiency.

We can track the current character and its count. For example, start with the first character, count = 1. Then for each subsequent character, check if it's the same as current. If yes, increment count. Else, append the current character and count to the result, then reset current character and count.

But we need to handle the case where the string is empty. Wait, the input could be empty, which returns empty. So, in that case, the method returns "".

So, let's outline the steps:

1. Check if s is null. If yes, throw IllegalArgumentException.

2. If s is empty, return empty string.

3. Initialize a StringBuilder for the result.

4. Initialize currentChar as the first character of s, count as 1.

5. Iterate from the second character (index 1) to the end:

   a. For each character, compare to currentChar.

   b. If same, increment count.

   c. Else, append currentChar and count to the result, then set currentChar to this new character, count to 1.

6. After the loop ends, append the last currentChar and count to the result.

7. Return the result as a string.

Wait, but what if the input is empty? Well, step 2 handles that. So, for example, if the input is "", return "".

Let me test some examples.

Test case 1: "aaabcc" → a3b1c2. Let's see:

Loop starts with currentChar 'a', count 1. Next character is 'a' again, count becomes 2, then 3. Then next is 'b', so append 'a3', then currentChar is 'b', count 1. Then next is 'c', append 'b1', currentChar 'c', count 1. Then next is 'c', count becomes 2. Loop ends. Append 'c2'. Result is a3b1c2. Correct.

Another test case: "a" → "a1". Correct.

Another test case: "aaaaa" → "a5". Correct.

Another case: "aabbaa" → "a2b2a2". Correct.

Now, handling the null case. So, in the method, first check if s is null. So:

public static String compress(String s) {
    if (s == null) {
        throw new IllegalArgumentException("Input string cannot be null");
    }
    if (s.isEmpty()) {
        return "";
    }
    // rest of the code
}

Wait, but the problem says to throw IllegalArgumentException for null. So that's correct.

Now, how to implement the rest. Let's code it.

Initialize:

StringBuilder result = new StringBuilder();

char currentChar = s.charAt(0);
int count = 1;

Then loop from index 1 to s.length() - 1:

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

After the loop, append the last currentChar and count.

result.append(currentChar).append(count);

Then return result.toString();

Wait, but what if the string is empty? Well, the code handles that in the if (s.isEmpty()) return "";.

So putting it all together.

But wait, what if the input is empty? For example, s is "", then return "".

So, the code:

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
            current to c;
            count = 1;
        }
    }
    result.append(currentChar).append(count);
    return result.toString();
}

Wait, but in the loop, when we have a different character, we append the currentChar and count. Then set currentChar to c, count to 1.

Yes.

But let me test for the case where the string is "a", then the loop doesn't run. Then after the loop, append currentChar (a) and count (1). So returns "a1". Which is correct.

Another example: "aaaabbb" → "a4b3".

Yes.

But what about runs longer than 9? Like "aaaaaaaaaaaa" (12 a's). The code would append "a12". Correct.

So this code should handle all cases.

Now, check for the empty string. For example, if s is empty, returns empty.

Now, what about if the input is null? The code throws the exception.

So, that's the code.

Now, code:

So the class is called Solution. The method is public static String compress(String s).

Now, code:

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

Wait, but in the code, the loop runs from i=1 to s.length() - 1. Because the loop condition is i < s.length(). So for example, if the string is length 1, the loop doesn't run. Then after the loop, append the currentChar and count. Which is correct.

Yes.

So this should work.

Now, test case for "aaabcc" → "a3b1c2".

Let me simulate:

s is "aaabcc".

currentChar is 'a', count 1.

i=1: c is 'a' → count 2.

i=2: c is 'a' → count 3.

i=3: c is 'b' → different. Append 'a3'. currentChar becomes 'b', count 1.

i=4: c is 'c' → different. Append 'b1'. currentChar becomes 'c', count 1.

i=5: c is 'c' → count becomes 2. Loop ends.

Append 'c2'. So result is a3b1c2. Correct.

Yes.

Another test case: empty string → returns empty. Correct.

Another case: "a" → returns "a1".

Another case: "aaaaa" → "a5".

Another case: "aabbaa" → "a2b2a2".

Yes.

So the code should be correct.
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