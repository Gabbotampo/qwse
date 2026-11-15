```java
public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException("Input string cannot be null");
        }

        if (s.isEmpty()) {
            return "";
        }

        StringBuilder result = new StringBuilder();
        int i = 0;

        while (i < s.length()) {
            char currentChar = s.charAt(i);
            int count = 1;

            // Count consecutive occurrences of the current character
            while (i + count < s.length() && s.charAt(i + count) == currentChar) {
                count++;
            }

            // Append character and its count
            result.append(currentChar).append(count);
            i += count;
        }

        return result.toString();
    }
}
```