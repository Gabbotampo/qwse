```java
public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException("String cannot be null");
        }

        if (s.isEmpty()) {
            return "";
        }

        StringBuilder compressed = new StringBuilder();
        char prevChar = s.charAt(0);
        int count = 1;

        for (int i = 1; i < s.length(); i++) {
            if (s.charAt(i) == prevChar) {
                count++;
            } else {
                compressed.append(prevChar).append(count);
                prevChar = s.charAt(i);
                count = 1;
            }
        }

        compressed.append(prevChar).append(count);
        return compressed.toString();
    }
}
```