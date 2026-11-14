<think>
Okay, I need to write a Java class called Solution with a static method compress that does run-length encoding. Let's think about how to approach this.

First, the method compress takes a String s. The requirements say that each maximal run of the same character is replaced by the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is empty, return an empty string. And if the input is null, throw IllegalArgumentException.

So, first, check if s is null. If it is, throw the exception. Then process the string.

How to process the string? Let's think about iterating through each character and counting consecutive same characters.

Initialize a result string. Let's start with the first character. Then, for each subsequent character, check if it's the same as the previous. If it is, increment the count. Otherwise, append the previous character and count to the result, then reset the count for the new character.

But we need to handle the case where the string is empty. So, if the input is empty, return empty string.

Let me outline the steps:

1. Check if s is null. If yes, throw IllegalArgumentException.
2. If s is empty, return "".
3. Initialize a result StringBuilder.
4. Initialize current character as the first character, count as 1.
5. Iterate from the second character to the end:
   a. For each character, compare with current.
   b. If same, increment count.
   c. Else, append current char and count to result, then set current to this new char, count to 1.
6. After the loop ends, append the last current char and count to the result.
7. Return the result as a string.

Wait, but what if the input is a single character? Like "a" would become "a1".

Yes, that's correct. For example, the input "a" would be processed as current char 'a', count 1. Then after loop, append it, resulting in "a1".

Now, the code structure:

In the compress method:

Check if s == null: throw new IllegalArgumentException();

if (s.isEmpty()) return "";

Then, create a StringBuilder.

Initialize currentChar as s.charAt(0), count = 1.

Loop from i = 1 to s.length() - 1:

for (int i = 1; i < s.length(); i++) {

   char current = s.charAt(i);

   if (current == currentChar) {

      count++;

   } else {

      append currentChar and count to result.

      currentChar = current;

      count = 1;

   }

}

After the loop, append the currentChar and count.

Then return the result.toString();

Wait, but how to handle the appending? For example, when we have a run of characters, we need to add the character followed by the count.

So, for each time we finish a run, we add the char and the count as a string.

So, in the code:

StringBuilder result = new StringBuilder();

Then, for each time we have a new run, we do:

result.append(currentChar).append(count);

But wait, for the first run, when we process the first character, we have to add it after the loop.

Wait, the loop starts from i=1. So, for example, for the string "aaabcc", the initial currentChar is 'a', count 1. Then, i=1, which is 'a', so count becomes 2. i=2, 'a' again, count 3. i=3, which is 'b' different from 'a', so append 'a3' to result, then currentChar is 'b', count 1. Then i=4 is 'c', append 'b1', currentChar 'c', count 1. Then i=5 is 'c', count 2. Loop ends. Then append 'c2'.

So the result would be a3b1c2, which is correct.

Yes, that seems to work.

Now, code:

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

Wait, but what if the input is empty? The first check returns "".

Testing edge cases:

Case 1: s is empty. Return "".

Case 2: s is "a" → returns "a1".

Case 3: s is "aaaaa" → "a5".

Case 4: s is "aabbaa" → "a2b2a2".

Yes.

Now, check for null input. For example, if s is null, the code throws the exception.

Now, what about runs longer than 9? Like "aaaaaaaaaaaa" (12 a's) → "a12".

Yes, the code will count 12, append as "a12".

So, the code seems to handle all cases.

Now, code:

Implement the Solution class with this method.

The problem says to not write a main method, so the class is just:

public class Solution {

   public static String compress(String s) {

      // code here

   }

}

So, the complete code:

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

Testing this code.

Test case 1: s = "aaabcc" → "a3b1c2".

Yes.

Test case 2: s = "" → return "".

Test case 3: s = "a" → "a1".

Test case 4: s = "aaaaa" → "a5".

Test case 5: s = "aabbaa" → "a2b2a2".

All correct.

Now, check for null input: if s is null, it throws IllegalArgumentException.

Yes.

So, this should be correct.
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