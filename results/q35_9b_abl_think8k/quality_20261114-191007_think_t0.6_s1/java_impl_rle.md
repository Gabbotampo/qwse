<think>

</think>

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
        int count = 1;

        for (int i = 0; i < s.length(); i++) {
            // Check if the next character is the same as the current one
            if (i + 1 < s.length() && s.charAt(i) == s.charAt(i + 1)) {
                count++;
            } else {
                // Append character and its count
                result.append(s.charAt(i)).append(count);
                count = 1; // Reset count for the next run
            }
        }

        return result.toString();
    }
}
```