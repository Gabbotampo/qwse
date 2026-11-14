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
        char currentChar = s.charAt(0);
        int count = 1;
        
        for (int i = 1; i < s.length(); i++) {
            if (s.charAt(i) == currentChar) {
                count++;
            } else {
                result.append(currentChar).append(count);
                currentChar = s.charAt(i);
                count = 1;
            }
        }
        
        // Append the last run
        result.append(currentChar).append(count);
        
        return result.toString();
    }
}
```