```cpp
#include <vector>
#include <pair>
#include <algorithm>
#include <queue>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    std::vector<int> result;
    std::queue<int> q;

    // Push nodes with in-degree 0 in sorted order (0 to n-1)
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            q.push(i);
        }
    }

    while (!q.empty()) {
        int u = q.front();
        q.pop();
        result.push_back(u);

        for (int v : adj[u]) {
            in_degree[v]--;
            if (in_degree[v] == 0) {
                q.push(v);
            }
        }
    }

    // If result size equals n, it's a valid topological order; otherwise, there was a cycle
    if (result.size() != static_cast<size_t>(n)) {
        return {};
    }

    return result;
}
```