```java
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public class Solution {
    public static List<List<Integer>> permutations(int[] a) {
        List<List<Integer>> result = new ArrayList<>();
        boolean[] used = new boolean[a.length];
        Arrays.sort(a); // Sort to handle duplicates properly
        
        backtrack(a, used, new ArrayList<>(), result);
        return result;
    }
    
    private static void backtrack(int[] a, boolean[] used, List<Integer> current, List<List<Integer>> result) {
        if (current.size() == a.length) {
            result.add(new ArrayList<>(current));
            return;
        }
        
        for (int i = 0; i < a.length; i++) {
            if (used[i]) continue;
            // Skip duplicates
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