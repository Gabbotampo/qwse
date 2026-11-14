```cpp
#include <vector>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<int> result;
    std::vector<int> in_degree(n, 0);
    std::priority_queue<int, std::vector<int>, std::greater<int>> q;

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        in_degree[v]++;
        q.push(u);
    }

    while (!q.empty()) {
        int u = q.top();
        q.pop();

        result.push_back(u);

        for (int v = 0; v < n; ++v) {
            for (const auto& edge : edges) {
                if (edge.first == u && edge.second == v) {
                    in_degree[v]--;
                    if (in_degree[v] == 0) {
                        q.push(v);
                    }
                    break;
                }
            }
        }
    }

    if (result.size() != n) {
        return std::vector<int>();
    }

    return result;
}
```