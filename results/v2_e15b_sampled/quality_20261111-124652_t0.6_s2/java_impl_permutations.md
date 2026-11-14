```java
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public class Solution {
    public static List<List<Integer>> permutations(int[] a) {
        Arrays.sort(a);
        List<List<Integer>> result = new ArrayList<>();
        boolean[] used = new boolean[a.length];
        backtrack(a, used, new ArrayList<>(), result);
        return result;
    }

    private static void backtrack(int[] a, boolean[] used, List<Integer> path, List<List<Integer>> result) {
        if (path.size() == a.length) {
            result.add(new ArrayList<>(path));
            return;
        }
        for (int i = 0; i < a.length; i++) {
            if (used[i]) continue;
            if (i > 0 && a[i] == a[i - 1] && !used[i - 1]) continue;
            used[i] = true;
            path.add(a[i]);
            backtrack(a, used, path, result);
            path.remove(path.size() - 1);
            used[i] = false;
        }
    }
}
```