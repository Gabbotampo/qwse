```java
import java.util.*;

class Solution {
    public static List<List<Integer>> permutations(int[] a) {
        List<List<Integer>> result = new ArrayList<>();
        Arrays.sort(a);
        backtrack(a, new boolean[a.length], new ArrayList<>(), result);
        return result;
    }

    private static void backtrack(int[] a, boolean[] used, List<Integer> current, List<List<Integer>> result) {
        if (current.size() == a.length) {
            result.add(new ArrayList<>(current));
            return;
        }
        for (int i = 0; i < a.length; i++) {
            if (used[i]) continue;
            if (i > 0 && a[i] == a[i - 1] && !used[i - 1]) continue;
            used[i] = true;
            current.add(a[i]);
            backtrack(a, used, current, result);
            current.remove(current.size() - 1);
            used[i] = false;
        }
    }
}
```