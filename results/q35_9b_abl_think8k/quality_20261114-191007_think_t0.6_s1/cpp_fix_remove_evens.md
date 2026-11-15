<think>

</think>

```cpp
#include <vector>

void remove_evens(std::vector<int>& v) {
    for (auto it = v.begin(); it != v.end(); ++it) {
        if (*it % 2 == 0) {
            it = v.erase(it); // erase returns the next valid iterator
        }
    }
}
```