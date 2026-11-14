<think>
Okay, I need to write a Java class called Solution with a compress method that does run-length encoding. Let's think about how to approach this.

First, the method is public static String compress(String s). So it takes a string and returns a compressed version. The requirements are that each run of the same character is replaced by the character followed by the count. For example, "aaabcc" becomes "a3b1c2". Also, if the input is empty, return empty. And if the input is null, throw IllegalArgumentException.

So first, check if the input is null. If s is null, throw the exception. Then handle the empty string case, which returns "".

Now, for the compression part. How to process the string?

I'll need to iterate through each character and count consecutive occurrences.

Let me think of steps:

Initialize a result string. Then, iterate through the input string, keeping track of the current character and its count.

For example, start with the first character, count how many times it repeats consecutively. Then append the character and the count to the result. Then move to the next different character and repeat.

So, let's think of variables:

currentChar: the character we're counting.
currentCount: the number of times it has been seen consecutively.
result: a StringBuilder to build the result.

Initialize currentChar as the first character, currentCount as 1. Then loop from index 1 to the end of the string.

For each character in the string:

- if it's the same as currentChar, increment currentCount.
- else, append currentChar and currentCount to the result, then set currentChar to this new character, reset currentCount to 1.

After the loop ends, we need to append the last currentChar and currentCount to the result.

But what if the input is empty? Well, we handle that before starting.

So steps:

Check if s is null: throw exception.

if s is empty, return "".

Else:

Initialize result as new StringBuilder.

currentChar = s.charAt(0)

currentCount = 1

loop from i=1 to s.length()-1:

   if s.charAt(i) == currentChar:

      currentCount++

   else:

      append currentChar and currentCount to result

      currentChar = s.charAt(i)

      currentCount = 1

After loop ends, append the last currentChar and currentCount.

Then return result.toString()

Wait, but for the case where the string is length 0, we return empty. So that's handled.

Testing some examples.

Test case 1: "aaabcc" → a3b1c2.

Let's see:

currentChar is 'a', count 1. Next character is 'a', count becomes 2, then 3. Next is 'b' which is different. So append 'a3' to result. Then currentChar is 'b', count 1. Next is 'c', append 'b1'. Then currentChar is 'c', count 1. Then next is 'c', count becomes 2. Loop ends. Append 'c2'. Result is a3b1c2. Correct.

Another test case: "a" → "a1".

Another case: "aaaaa" → "a5".

Another case: "" → "".

What about null input? The method throws IllegalArgumentException.

Now, code:

Implementing this in Java.

First, handle null:

if (s == null) throw new IllegalArgumentException();

if (s.isEmpty()) return "";

Then, initialize:

StringBuilder result = new StringBuilder();

char currentChar = s.charAt(0);

int currentCount = 1;

for (int i = 1; i < s.length(); i++) {

   char c = s.charAt(i);

   if (c == currentChar) {

      currentCount++;

   } else {

      result.append(currentChar).append(currentCount);

      currentChar = c;

      currentCount = 1;

   }

}

// After loop, append the last part

result.append(currentChar).append(currentCount);

return result.toString();

Wait, but for the case where the string is empty, we return "".

Yes.

Now, code:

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

        int currentCount = 1;

        for (int i = 1; i < s.length(); i++) {

            char c = s.charAt(i);

            if (c == currentChar) {

                currentCount++;

            } else {

                result.append(currentChar).append(currentCount);

                currentChar = c;

                currentCount = 1;

            }

        }

        // Append the last character and count

        result.append(currentChar).append(currentCount);

        return result.toString();

    }

}

Wait, but what if the string is length 1? Like "a"?

Then, the loop doesn't run. Then, append currentChar and currentCount (1). So returns "a1", which is correct.

Yes.

Testing the empty string returns "".

What about "aaaaa"? The loop runs for i from 1 to 4 (since length is 5). Each time, c is 'a', so currentCount increments. After loop, append 'a5'.

Yes.

What about runs longer than 9? Like "aaaaaaaaaaaa" (12 a's). The code appends "a12", which is correct.

So this should handle all cases.

Now, check for null input. For example, compress(null) throws IllegalArgumentException.

Yes.

So the code should be correct.

Now, write the code in the required format: a fenced code block with the complete code, nothing else.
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
        int currentCount = 1;
        for (int i = 1; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == currentChar) {
                currentCount++;
            } else {
                result.append(currentChar).append(currentCount);
                currentChar = c;
                currentCount = 1;
            }
        }
        result.append(currentChar).append(currentCount);
        return result.toString();
    }
}
```