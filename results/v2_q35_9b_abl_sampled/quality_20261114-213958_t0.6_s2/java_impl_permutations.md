```java
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public class Solution {
    public static List<List<Integer>> permutations(int[] a) {
        List<List<Integer>> result = new ArrayList<>();
        if (a == null || a.length == 0) {
            return result;
        }
        
        Arrays.sort(a);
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
            // Skip duplicates: if the number is same as previous and previous wasn't used,
            // it means we already handled the first occurrence of this number for this position.
            if (i > 0 && a[i] == a[i - 1] && !used[i - 1]) {
                continue;
            }
            
            if (used[i]) {
                continue;
            }
            
            used[i] = true;
            current.add(a[i]);
            
            backtrack(a, used, current, result);
            
            current.remove(current.size() - 1);
            used[i] = false;
        }
    }
}
```