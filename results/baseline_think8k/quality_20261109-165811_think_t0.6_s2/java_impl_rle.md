<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let me think about how to approach this.

First, the method must take a String s and return the compressed string. The input can't be null, so I need to check for that. If s is null, throw an IllegalArgumentException.

So, the first step is to check if s is null. If it is, throw the exception.

Now, for the compression part. Let's think about how to process each character and count the runs.

I'll need to iterate through the string, keeping track of the current character and its count. For example, for "aaabcc", the first run is 'a' with count 3, then 'b' with count 1, then 'c' with count 2.

So, I can initialize a result string, maybe using a StringBuilder for efficiency. Let's start with a StringBuilder.

Initialize variables: currentChar as the first character, count as 1. Then loop from the second character onwards.

Wait, but what if the string is empty? Well, the problem says that "" returns "", so that's handled.

Let me outline the steps:

1. Check if s is null. Throw exception.
2. If the string is empty, return empty string.
3. Initialize a StringBuilder.
4. Initialize currentChar as the first character, count as 1.
5. Loop from index 1 to the end of the string:
   a. For each character, compare to currentChar.
   b. If same, increment count.
   c. Else, append currentChar and count to the result, then set currentChar to the new character, reset count to 1.
6. After the loop ends, append the last currentChar and count.
7. Return the result as a string.

Wait, but what if the string is empty? Like, the input is "", then we return "".

So, the code structure would be:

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
    // After loop, append the last run
    result.append(currentChar).append(count);
    return result.toString();
}

Wait, but what if the input is a single character? Like "a". Then the loop doesn't run, and the code appends 'a' and 1. Which is correct.

Testing the example "aaabcc" would process as:

Loop starts at index 1. The first character is 'a', count is 1. Then next is 'a' again, count becomes 2, then 3. Then index 3 is 'b', different from 'a'. So append 'a3', then currentChar is 'b', count 1. Then next is 'c', append 'b1', currentChar 'c', count 1. Then next is 'c' again, count becomes 2. Loop ends. Append 'c2'. So the result is a3b1c2. Which is correct.

Another test case: "aaaaaaaaaaaa" (12 a's). The code would count 12, so the output is a12. Correct.

What about empty string? The code returns "" as required.

What about null input? It throws the exception. That's correct.

But wait, what if the input is null? The first check is s == null, then throw. So that's handled.

So, that seems to cover all cases.

Now, I need to code this into the Solution class. The method is public static String compress(String s).

So the code would be:

class Solution {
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

Wait, but what if the input is "a"? The code would process the loop (i starts at 1, which is equal to s.length() (1), so the loop doesn't run. Then append currentChar (a) and count 1. So returns "a1". Which is correct.

Yes, that's correct. So this code should handle all cases.

Now, check for the empty string. The code returns "" as required.

Another test case: "ab" would become "a1b1".

Yes.

So this code should work.
</think>

```java
class Solution {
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