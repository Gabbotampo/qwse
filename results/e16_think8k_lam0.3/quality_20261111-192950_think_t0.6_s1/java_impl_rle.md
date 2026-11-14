<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method should take a String s and return the compressed version. The example given is "aaabcc" becomes "a3b1c2". Also, empty string returns empty. And if the input is null, I have to throw an IllegalArgumentException.

So, step by step. First, check if the input is null. If it is, throw the exception. Then, handle the empty string case, which just returns "".

For the compression part, I need to iterate through the string and track consecutive characters. Let's think about how to do that. Maybe use a loop that goes through each character, keeping track of the current character and its count.

Initialize a StringBuilder to build the result. Start with the first character, set count to 1. Then for each subsequent character, check if it's the same as the current. If yes, increment count. If not, append the current character and count to the StringBuilder, then reset current to the new character and count to 1.

Wait, but what if the string is empty? We already handled that case. So after processing all characters, we need to append the last current character and count.

Let me outline the steps:

1. Check if s is null → throw exception.
2. If s is empty → return "".
3. Initialize variables: currentChar as s.charAt(0), count = 1, result as new StringBuilder().
4. Loop from index 1 to s.length() - 1:
   a. For each char at i, compare with currentChar.
   b. If same, increment count.
   c. Else, append currentChar and count to result, then set currentChar to this new char, count = 1.
5. After loop ends, append the last currentChar and count.
6. Return the result.toString().

Wait, but what about runs longer than 9? Like "aaaaaaaaaaaa" becomes "a12". The code should handle that automatically because the count is just an integer, and when we append it as a string, it will convert to whatever digits are needed. So no problem there.

Let me test with the example "aaabcc". Let's walk through:

currentChar is 'a', count=1. Next char is 'a' → count=2. Next 'a' → count=3. Then next is 'b', different. So append 'a3' to result. Then currentChar becomes 'b', count=1. Next is 'c', different. Append 'b1'. Then currentChar becomes 'c', count=1. Then end of loop. Append 'c1'? Wait, but the example says "a3b1c2". Oh, right, because after 'b' comes two 'c's. Wait, in the example input "aaabcc", the 'c's are two. So in the loop:

After processing the 'b', the next char is 'c', so append 'b1', then currentChar becomes 'c', count=1. Then next char is another 'c', so count becomes 2. Then loop ends, append 'c2'. So the result is a3b1c2. Correct.

So the code should handle that.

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

Wait, but what if the string has only one character? Like "a". Then the loop doesn't run, and after appending currentChar and count (which is 1), returns "a1". Which is correct.

Another test case: "aaaaaabbb" → "a5b3".

Yes, that should work.

Edge case: empty string returns empty. Null throws exception.

Looks good. I think that's all.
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