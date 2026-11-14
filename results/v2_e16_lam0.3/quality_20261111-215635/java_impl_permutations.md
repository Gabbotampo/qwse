```java
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

class Solution {
    public static List<List<Integer>> permutations(int[] a) {
        List<List<Integer>> result = new ArrayList<>();
        if (a == null || a.length == 0) return result;
        Arrays.sort(a);
        backtrack(a, 0, new ArrayList<>(), result);
        return result;
    }

    private static void backtrack(int[] a, int start, List<Integer> current, List<List<Integer>> result) {
        if (start == a.length) {
            result.add(new ArrayList<>(current));
            return;
        }
        for (int i = start; i < a.length; i++) {
            if (i > start && a[i] == a[i - 1]) continue;
            current.add(a[i]);
            backtrack(a, start + 1, current, result);
            current.remove(current.size() - 1);
        }
    }
}
```