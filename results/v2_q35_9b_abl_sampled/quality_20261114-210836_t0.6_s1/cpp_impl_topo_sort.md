```cpp
#include <vector>
#include <pair>
#include <algorithm>
#include <optional>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& [u, v] : edges) {
        adj[u].push_back(v);
        in_degree[v]++;
    }

    std::vector<int> result;
    // Use a vector as a priority queue (sorted) to pick smallest index first
    std::vector<int> q;
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            q.push_back(i);
        }
    }

    // Sort the initial queue to ensure deterministic order for the first batch
    std::sort(q.begin(), q.end());

    // We'll simulate a min-heap behavior manually or just keep it sorted
    // Since n is small-ish, sorting every time is fine, but let's do a simple
    // approach: extract min, then insert back maintaining order.
    // Actually, for strict "smallest index first" at each step, we can use
    // std::priority_queue with greater, or just sort repeatedly.
    // Let's use std::priority_queue for O(log n) pops, which is standard.
    
    // Re-implementing with priority_queue for clarity and efficiency
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    
    // Reset q to use for initial population
    q.clear();
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            pq.push(i);
        }
    }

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

    // If result size matches n, it's a valid topological sort
    if (result.size() != static_cast<size_t>(n)) {
        return {}; // Cycle detected
    }

    return result;
}
```