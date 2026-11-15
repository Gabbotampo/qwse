```java
import java.util.*;

public class Solution {
    // Returns the words grouped by their first letter (lowercase), each group in input order.
    public static Map<Character, List<String>> group(List<String> words) {
        Map<Character, List<String>> m = new TreeMap<>();
        for (String w : words) {
            if (w.isEmpty()) {
                continue;
            }
            char k = Character.toLowerCase(w.charAt(0));
            List<String> list = m.get(k);
            if (list == null) {
                list = new ArrayList<>();
                m.put(k, list);
            }
            list.add(w);
        }
        return m;
    }
}
```