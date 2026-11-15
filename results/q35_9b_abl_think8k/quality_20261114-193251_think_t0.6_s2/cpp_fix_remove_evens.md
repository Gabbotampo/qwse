<think>

</think>

```cpp
#include <vector>

void remove_evens(std::vector<int>& v) {
    for (auto it = v.begin(); it != v.end(); ++it) {
        if (*it % 2 == 0) {
            v.erase(it);
            // Don't increment 'it' here, as erasing shifts the next element to the current position
        }
    }
}
```