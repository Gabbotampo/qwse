<think>
Okay, I need to write a Java class called Solution with a method compress that does run-length encoding. Let's think about how to approach this.

First, the method compress takes a String s. The requirements say that each maximal run of the same character is replaced by the character followed by the run length. For example, "aaabcc" becomes "a3b1c2". Also, if the input is an empty string, return an empty string. And if the input is null, throw an IllegalArgumentException.

So, first, I need to handle the null case. So, check if s is null, throw the exception.

Then, for the empty string, just return "".

Now, for the actual processing. Let's think about how to iterate through the string and track runs.

Initialize a result string. We can use a StringBuilder for efficiency.

We'll need to keep track of the current character and its count. Start with the first character, count as 1. Then iterate from the second character onwards.

For each character in the string:

- if it's the same as the current character, increment count.
- else, append the current character and count to the result, then reset current character and count to 1.

After the loop ends, don't forget to append the last run.

But what if the string is empty? Well, we already handled that case before.

So steps:

Check if s is null: throw exception.

if s is empty, return "".

Initialize a StringBuilder.

Initialize currentChar as the first character, count as 1.

Loop from index 1 to s.length() - 1:

for (int i = 1; i < s.length(); i++) {

   char current = s.charAt(i);

   if (current == currentChar) {

       count++;

   } else {

       append currentChar and count to the result.

       currentChar = current;

       count = 1;

   }

}

After the loop, append the last currentChar and count.

Then return the result.toString().

Wait, but what if the string is of length 0? We already handled that.

Testing some examples:

For "aaabcc", the steps would be:

currentChar is 'a', count 1.

i=1: 'a' same, count 2.

i=2: 'a' same, count 3.

i=3: 'b' different. append 'a3', currentChar becomes 'b', count 1.

i=4: 'c' different. append 'b1', currentChar 'c', count 1.

i=5: 'c' same, count 2.

Loop ends. Append 'c2'. Result is a3b1c2.

Which is correct.

Another example: "a" becomes "a1".

What about "aaaaa" (5 a's) becomes "a5".

What about "a" followed by 10 a's? "a11".

Now, handling the edge cases.

What if the input is null? The method throws IllegalArgumentException.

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

        // append the last run

        result.append(currentChar).append(count);

        return result.toString();

    }

}

Wait, but what if the string is empty? We return "".

But in the code, if s is empty, return "".

But what if s is length 0? The code returns "".

Yes.

Testing for empty string: returns "".

Testing for null: throws exception.

What about a string with all same characters?

Like "aaaaa" returns "a5".

Yes.

What about a string with one character? "a" returns "a1".

Yes.

What about "aabbaa"?

Processing:

i=0: currentChar is 'a', count 1.

i=1: 'a' same, count 2.

i=2: 'b' different. append 'a2', currentChar 'b', count 1.

i=3: 'b' same, count 2.

i=4: 'a' different. append 'b2', currentChar 'a', count 1.

i=5: 'a' same, count 2.

Loop ends. append 'a2'.

Result is a2b2a2.

Which is correct.

So the code seems to handle that.

Now, check for runs longer than 9. For example, "aaaaaaaaaaaa" (12 a's) becomes "a12".

Yes, the code appends count as 12, which is correct.

So the code should work.

Now, code:

Make sure to handle the case where the string is empty.

Now, the code is written as:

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

That's the code. Now, check for the case where the string is length 1.

For example, "a" returns "a1".

Yes.

Another case: "ab" becomes "a1b1".

Yes.

What about "aabb" becomes "a2b2".

Yes.

Looks good.

So the code should be correct.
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