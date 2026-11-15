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
        int n = s.length();
        int i = 0;
        while (i < n) {
            char currentChar = s.charAt(i);
            int count = 1;
            while (i + 1 < n && s.charAt(i + 1) == currentChar) {
                count++;
                i++;
            }
            result.append(currentChar);
            result.append(count);
            i++;
        }
        return result.toString();
    }
}
```