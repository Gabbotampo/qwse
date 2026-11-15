```java
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

public class Solution {
    public static List<List<Integer>> permutations(int[] a) {
        List<List<Integer>> result = new ArrayList<>();
        if (a == null || a.length == 0) {
            return result;
        }

        Arrays.sort(a); // Sort to handle duplicates and ensure lexicographic start
        boolean[] used = new boolean[a.length];
        List<Integer> current = new ArrayList<>();

        backtrack(a, used, current, result);
        return result;
    }

    private static void backtrack(int[] a, boolean[] used, List<Integer> current, List<List<Integer>> result) {
        if (current.size() == a.length) {
            result.add(new ArrayList<>(current));
            return;
        }

        for (int i = 0; i < a.length; i++) {
            // Skip duplicates: if current number is same as previous and previous wasn't used,
            // it means the previous was skipped in an earlier iteration, so we skip this one too.
            if (i > 0 && a[i] == a[i - 1] && !used[i - 1]) {
                continue;
            }

            if (!used[i]) {
                used[i] = true;
                current.add(a[i]);
                backtrack(a, used, current, result);
                current.remove(current.size() - 1);
                used[i] = false;
            }
        }
    }
}
```