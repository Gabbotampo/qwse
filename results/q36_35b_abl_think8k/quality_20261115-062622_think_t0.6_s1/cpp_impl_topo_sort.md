

```cpp
#include <vector>
#include <queue>
#include <utility>
#include <vector>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> indeg(n, 0);
    
    for (const auto& e : edges) {
        adj[e.first].push_back(e.second);
        indeg[e.second]++;
    }
    
    // Use a min-heap to always pick the smallest index among available nodes
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    
    for (int i = 0; i < n; i++) {
        if (indeg[i] == 0) {
            pq.push(i);
        }
    }
    
    std::vector<int> result;
    while (!pq.empty()) {
        int u = pq.top();
        pq.pop();
        result.push_back(u);
        
        for (int v : adj[u]) {
            indeg[v]--;
            if (indeg[v] == 0) {
                pq.push(v);
            }
        }
    }
    
    if (result.size() != static_cast<size_t>(n)) {
        return {};
    }
    
    return result;
}
```