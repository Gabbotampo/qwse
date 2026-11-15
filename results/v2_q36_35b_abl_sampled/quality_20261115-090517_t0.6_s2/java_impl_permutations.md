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
        
        // Sort the array to ensure lexicographic order
        int[] sorted = a.clone();
        Arrays.sort(sorted);
        
        // Use next permutation approach to generate all distinct permutations
        // We'll use a boolean array to track used elements, but since we handle duplicates,
        // we need to be careful. Actually, let's use the next permutation method on the sorted array.
        
        // Convert sorted array to list for easier handling
        List<Integer> current = new ArrayList<>();
        for (int val : sorted) {
            current.add(val);
        }
        
        // Generate all distinct permutations using next permutation
        do {
            result.add(new ArrayList<>(current));
        } while (nextPermutation(current));
        
        return result;
    }
    
    private static boolean nextPermutation(List<Integer> list) {
        int n = list.size();
        
        // Find the largest index i such that list[i] < list[i + 1]
        int i = n - 2;
        while (i >= 0 && list.get(i) >= list.get(i + 1)) {
            i--;
        }
        
        if (i < 0) {
            return false;
        }
        
        // Find the largest index j such that list[i] < list[j]
        int j = n - 1;
        while (list.get(j) <= list.get(i)) {
            j--;
        }
        
        // Swap list[i] and list[j]
        int temp = list.get(i);
        list.set(i, list.get(j));
        list.set(j, temp);
        
        // Reverse the suffix starting at i + 1
        int left = i + 1;
        int right = n - 1;
        while (left < right) {
            temp = list.get(left);
            list.set(left, list.get(right));
            list.set(right, temp);
            left++;
            right--;
        }
        
        return true;
    }
}
```