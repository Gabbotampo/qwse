<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return the compressed string. The problem says that each maximal run of the same character is replaced by the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is empty, return an empty string. Oh right, and we have to throw IllegalArgumentException if the input is null. So first, check if s is null, throw the exception.

Now, how to process the string. Let's think about iterating through each character and counting consecutive duplicates.

Let me think of steps:

Initialize a result string. Maybe use a StringBuilder for efficiency.

We can track the current character and its count. Let's start with the first character, count as 1. Then iterate through the string from the second character onwards.

For each character in the string:

- If it's the same as the current character, increment the count.
- Else, append the current character and count to the result, then reset current character and count.

Wait, but we need to handle the case where the string is empty. Oh, but the input is checked for null, and if it's empty, return empty string.

So steps:

Check if s is null: throw exception.

If s is empty, return empty string.

Else, proceed.

Initialize a StringBuilder for the result.

Initialize currentChar as the first character, count as 1.

Then loop from index 1 to the end of the string:

For each index i:

if s.charAt(i) == currentChar, increment count.

else:

append currentChar and count to the result.

set currentChar to s.charAt(i), count to 1.

After the loop ends, we need to append the last currentChar and count to the result.

Then return the result as a string.

Wait, that's the general idea. Let me test this logic with an example.

Take "aaabcc".

Loop steps:

i=0: currentChar is 'a', count=1.

i=1: same as current, count becomes 2.

i=2: same, count 3.

i=3: 'b' != 'a', so append 'a3' to result. Now result is "a3". currentChar is 'b', count=1.

i=4: 'c' != 'b', append 'b1' → result is "a3b1". currentChar is 'c', count=1.

i=5: 'c' same, count becomes 2.

Loop ends. Append 'c2' → result is "a3b1c2". Which is correct.

Another example: "a" → returns "a1".

Another example: "aaaaa" → "a5".

What about empty string? The code checks for s being empty, returns empty.

What about null? Throws IllegalArgumentException.

So the code structure would be:

public static String compress(String s) {

    if (s == null) {

        throw new IllegalArgumentException("Input cannot be null");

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

    // Append the last character and count

    result.append(currentChar).append(count);

    return result.toString();

}

Wait, but what if the string is empty? Well, the code checks for s.isEmpty() and returns "".

But what if the string is length 1? Like "a". Then the loop doesn't run. Then the code appends currentChar and count (1) → "a1", which is correct.

Yes, that seems right.

Now, test case for "aaaaaaaaaaaa" → "a12".

Let's see: the loop runs from i=1 to 11 (since length is 12). Each step, the currentChar is 'a', count increments each time. After the loop, append 'a12' → correct.

Another case: "ab" → "a1b1".

Yes.

What about "aabbaa"? The steps:

currentChar is 'a', count=1.

i=1: 'a' → count 2.

i=2: 'b' → append 'a2', currentChar 'b', count 1.

i=3: 'b' → count 2.

i=4: 'a' → append 'b2', currentChar 'a', count 1.

i=5: 'a' → count 2. Loop ends. Append 'a2' → result is "a2b2a2".

Wait, original string is "aabbaa" → the compressed would be a2b2a2. Which is correct.

So the code seems to handle that.

Now, handle the case where the input is null. For example, if s is null, the first check throws the exception.

Now, what about the empty string? The code returns empty string.

So this should handle all cases.

Now, code structure.

The class is called Solution. The method is public static String compress(String s).

So the code would be:

public class Solution {

    public static String compress(String s) {

        if (s == null) {

            throw new IllegalArgumentException("Input cannot be null");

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

Wait, but what if the string is empty? The code returns empty string. That's correct.

But what if the input is null? The code throws the exception.

Yes.

So that's the code. Now, check for possible errors.

What if the string is length 0? The code returns empty string.

Yes.

What about the case where the string is all same characters? Like "aaaaa" → "a5".

Yes.

Another test case: "aabb" → "a2b2".

Yes.

So this should be correct.

Now, write the code as a fenced block.
</think>

```java
public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException("Input cannot be null");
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