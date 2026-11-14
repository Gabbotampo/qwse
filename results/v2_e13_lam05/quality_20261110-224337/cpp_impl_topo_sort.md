```cpp
#include <vector>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<int> adj[n];
    std::vector<int> in_degree(n, 0);
    
    // Build adjacency list and in-degree count
    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }
    
    // Use a priority queue to always pick the smallest index node with in-degree 0
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    
    // Initialize the queue with all nodes having in-degree 0
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            pq.push(i);
        }
    }
    
    std::vector<int> result;
    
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
    
    // If the result doesn't have all nodes, there's a cycle
    if (result.size() != n) {
        return {};
    }
    
    return result;
}
```