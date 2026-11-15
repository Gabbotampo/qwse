```cpp
#include <vector>
#include <queue>
#include <utility>
#include <vector>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    
    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }
    
    // Use a min-heap to always pick the smallest index node
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    
    for (int i = 0; i < n; i++) {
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
    
    // If there's a cycle, result won't contain all nodes
    if (result.size() != static_cast<size_t>(n)) {
        return {};
    }
    
    return result;
}
```