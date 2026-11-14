public class Main {
  public static void main(String[] args) {
    int[] a = {1, 3, 5, 7, 9, 11};
    for (int i = 0; i < a.length; i++) if (Solution.binarySearch(a, a[i]) != i) throw new AssertionError("miss " + a[i]);
    for (int x : new int[]{0, 2, 4, 12, -5}) if (Solution.binarySearch(a, x) != -1) throw new AssertionError("false hit " + x);
    if (Solution.binarySearch(new int[0], 3) != -1) throw new AssertionError("empty");
    System.out.println("OK");
  }
}
