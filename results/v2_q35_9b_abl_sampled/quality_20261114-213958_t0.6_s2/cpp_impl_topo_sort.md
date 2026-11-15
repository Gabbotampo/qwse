```cpp
#include <vector>
#include <utility>
#include <algorithm>
#include <queue>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    if (n == 0) return {};

    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    std::queue<int> q;
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            q.push(i);
        }
    }

    std::vector<int> result;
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

    return result.size() == static_cast<size_t>(n) ? result : {};
}
```