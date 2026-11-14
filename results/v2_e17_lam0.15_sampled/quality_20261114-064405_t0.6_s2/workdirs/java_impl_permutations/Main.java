import java.util.*;
public class Main { public static void main(String[] x) {
  String s = Solution.permutations(new int[]{2, 1, 1}).toString();
  if (!s.equals("[[1, 1, 2], [1, 2, 1], [2, 1, 1]]")) throw new AssertionError(s);
  if (Solution.permutations(new int[]{3, 1, 2}).size() != 6) throw new AssertionError("size");
  if (!Solution.permutations(new int[]{}).toString().equals("[[]]")) throw new AssertionError("empty");
  System.out.println("OK"); } }
