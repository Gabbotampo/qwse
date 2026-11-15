```java
import java.util.*;

public class Solution {
    public static List<List<Integer>> permutations(int[] a) {
        List<List<Integer>> result = new ArrayList<>();
        if (a == null || a.length == 0) {
            result.add(new ArrayList<>());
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
            // Skip if already used
            if (used[i]) {
                continue;
            }
            
            // Skip duplicates: if the previous element is the same and not used, skip
            if (i > 0 && a[i] == a[i - 1] && !used[i - 1]) {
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