<think>
Okay, I need to write a C++17 function for topological sorting. The function is called topo_sort and takes n and a vector of edges. The nodes are 0 to n-1. The edges are directed, and each pair (u, v) is u -> v. The result should be a topological order. If there's a cycle, return an empty vector. Also, when multiple nodes are available, pick the smallest index first, ensuring a unique answer.

First, I remember that topological sorting can be done using Kahn's algorithm, which uses in-degree counts and a queue. Since we need to pick the smallest index when there are multiple choices, we should use a priority queue (like a min-heap) instead of a regular queue. That way, the node with the smallest index is processed first.

So the steps are:

1. Build the adjacency list and in-degree array.
2. Initialize a priority queue with all nodes having in-degree zero.
3. While the queue is not empty:
   a. Dequeue the smallest node.
   b. Add it to the result.
   c. For each neighbor, decrement their in-degree. If any in-degree becomes zero, add to the queue.
4. If the result's size is less than n, there's a cycle, return empty vector.

Now, let's think about data structures. The adjacency list can be a vector of vectors. The in-degree is a vector of integers.

For the priority queue, C++ has std::priority_queue, which by default is a max-heap. To make it a min-heap, we can use a comparator. So, the priority queue will store the nodes, and when we push, it will order them by their index. So, the queue will pop the smallest index first.

Implementing this:

- Initialize adj as a vector of vectors. For each edge (u, v), add v to adj[u].
- Initialize in_degree as a vector of size n, initialized to 0. For each edge (u, v), increment in_degree[v] by 1.
- Create a priority queue (min-heap) with nodes where in_degree is zero.
- Then process as described.

Edge cases: n=0? Well, the function is called with n, so if n is 0, return empty vector. But according to the problem statement, nodes are 0..n-1, so n is at least 1? Or can be zero? The problem says "each pair (u, v) is a directed edge u->v". If n is 0, there are no nodes, so the result is empty.

Now, code steps:

Headers needed: <vector>, <queue>, <algorithm> for priority queue, and <numeric> for iota maybe? Or just use the standard headers.

The function:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {

    // build adjacency list and in_degree
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    for (const auto& e : edges) {
        int u = e.first;
        int v = e.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    // priority queue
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
            in_degree[v]--;
            if (in_degree[v] == 0) {
                q.push(v);
            }
        }
    }

    if (result.size() != n) {
        return {};
    }
    return result;
}

Wait, but in the case of a cycle, the result will have less than n elements, so return empty vector.

Yes. That should handle it.

Testing for example: if n=3, edges (0,1), (1,2), then the topological order is 0,1,2. If there's a cycle, like edges (0,1), (1,0), then in_degree for 0 and 1 are 1, so queue starts empty. result size is 0, returns empty.

Another case: n=2, edges (0,1), (1,0). Then in_degree for 0 and 1 are 1. So queue is empty. result is empty.

Yes.

Now, include the necessary headers. The function uses std::vector, std::priority_queue, and std::greater. So headers needed are:

#include <vector>
#include <queue>
#include <algorithm> // for std::greater?

Wait, the priority queue uses std::greater as the comparator. The headers needed are <vector>, <queue>, and <algorithm> for std::greater? Or is it in <queue>?

Actually, the std::priority_queue is in <queue>, and the comparator is std::greater<int>, which is in <functional> header. So, the headers needed are:

#include <vector>
#include <queue>
#include <functional>

But in C++17, the headers are included as needed.

So the code should include these headers.

Putting it all together.

The function is written as:

#include <vector>
#include <queue>
#include <functional>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    for (const auto& e : edges) {
        adj[e.first].push_back(e.second);
        in_degree[e.second]++;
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
            in_degree[v]--;
            if (in_degree[v] == 0) {
                q.push(v);
            }
        }
    }

    return (result.size() == n) ? result : std::vector<int>{};
}

Wait, the return statement can be written as:

return (result.size() == n) ? result : std::vector<int>{};

Yes.

So that's the code. Now, check for any possible errors.

What if n is zero? Then the loop for i from 0 to n-1 is not executed, and the queue is empty. The result is empty. So returns empty vector, which is correct.

Another case: n=1, no edges. Then in_degree[0] is 0, queue has 0. Processed, result has 1 element, returns [0].

Yes.

So this should handle all cases.
</think>

```cpp
#include <vector>
#include <queue>
#include <functional>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    for (const auto& e : edges) {
        adj[e.first].push_back(e.second);
        in_degree[e.second]++;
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
            in_degree[v]--;
            if (in_degree[v] == 0) {
                q.push(v);
            }
        }
    }

    return (result.size() == n) ? result : std::vector<int>{};
}
```