```java
public class Solution {
    public static int binarySearch(int[] a, int target) {
        int lo = 0, hi = a.length;
        while (lo < hi) {
            int mid = (lo + hi) >>> 1; // Use unsigned right shift to prevent integer overflow
            if (a[mid] == target) return mid;
            if (a[mid] < target) lo = mid + 1;
            else hi = mid;
        }
        return -1;
    }
}
```