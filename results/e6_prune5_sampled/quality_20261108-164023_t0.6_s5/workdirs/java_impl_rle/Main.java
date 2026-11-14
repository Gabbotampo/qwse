public class Main {
  static void eq(String a, String b) { if (!a.equals(b)) throw new AssertionError(a + " != " + b); }
  public static void main(String[] args) {
    eq(Solution.compress("aaabcc"), "a3b1c2");
    eq(Solution.compress(""), "");
    eq(Solution.compress("aaaaaaaaaaaa"), "a12");
    eq(Solution.compress("abAB"), "a1b1A1B1");
    try { Solution.compress(null); throw new AssertionError("no exception"); }
    catch (IllegalArgumentException expected) { }
    System.out.println("OK");
  }
}
