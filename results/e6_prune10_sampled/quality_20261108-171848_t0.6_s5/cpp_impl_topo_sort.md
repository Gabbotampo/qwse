```cpp
#include <vector>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<int> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        adj[edge.first].push_back(edge.second);
        ++in_degree[edge.second];
    }

    std::priority_queue<int, std::vector<int>, std::greater<int>> q;

    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            q.push(i);
        }
    }

    std::vector<int> result;
    while (!q.empty()) {
        int u = q.top();
        q.pop();
        result.push_back(u);

        for (int v : adj[u]) {
            if (--in_degree[v] == 0) {
                q.push(v);
            }
        }
    }

    return (static_cast<int>(result.size()) == n) ? result : std::vector<int>{};
}
```