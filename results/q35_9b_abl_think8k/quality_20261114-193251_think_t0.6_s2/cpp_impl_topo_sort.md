<think>

</think>

```cpp
#include <vector>
#include <utility>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        if (u < 0 || u >= n || v < 0 || v >= n) continue; // Safety check
        adj[u].push_back(v);
        in_degree[v]++;
    }

    // Min-heap to ensure smallest index is picked first
    std::vector<int> min_heap;
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            min_heap.push_back(i);
        }
    }

    // Sort the initial heap elements just in case, though std::vector acts as a heap here logically
    // Actually, since we push in order 0..n-1, it's already sorted. But let's use std::sort for clarity
    // or just rely on the fact that we iterate 0 to n-1.
    // To be strictly "min index first" with a heap structure, we can use std::priority_queue, 
    // but the requirement says "when several nodes are available pick the smallest index first".
    // A simple sorted vector works perfectly. Let's use the sorted vector approach for O(N) initial setup.
    
    // Re-evaluating: if we just push 0..n-1, it is sorted.
    // However, using std::priority_queue with std::greater is the classic "min-heap" approach.
    // Given the constraints and "unique" answer, let's use priority_queue for explicit min-heap semantics.
    
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            pq.push(i);
        }
    }

    std::vector<int> result;
    result.reserve(n);

    while (!pq.empty()) {
        int u = pq.top();
        pq.pop();
        result.push_back(u);

        for (int v : adj[u]) {
            in_degree[v]--;
            if (in_degree[v] == 0) {
                pq.push(v);
            }
        }
    }

    if (result.size() != static_cast<size_t>(n)) {
        return {}; // Cycle detected
    }

    return result;
}
```