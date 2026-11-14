public class Solution {
    public static String compress(String s) {
        if (s == null) {
            throw new IllegalArgumentException();
        }
        if (s.isEmpty()) {
            return "";
        }
        StringBuilder result = new StringBuilder();
        char prevChar = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char current = s.charAt(i);
            if (current == prevChar) {
                count++;
            } else {
                result.append(prevChar).append(count);
                prevChar = current;
                count = 1;
            }
        }
        result.append(prevChar).append(count);
        return result.toString();
    }
}
