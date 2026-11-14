import java.util.*;
public class Main {
  public static void main(String[] a) {
    Map<Character, List<String>> m = Solution.group(List.of("apple", "Bob", "avocado", "", "banana"));
    if (!m.toString().equals("{a=[apple, avocado], b=[Bob, banana]}")) throw new AssertionError(m.toString());
    System.out.println("OK");
  }
}
