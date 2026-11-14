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
