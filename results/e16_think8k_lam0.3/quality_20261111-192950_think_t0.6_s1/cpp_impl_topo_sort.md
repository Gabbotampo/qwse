<think>
Okay, I need to write a C++17 function called topo_sort that takes an integer n and a vector of edges, then returns a topological sort. If there's a cycle, return an empty vector. The nodes are numbered from 0 to n-1, and when multiple nodes are available, pick the smallest index first. So the answer is unique.

First, I remember that topological sorting can be done using Kahn's algorithm, which uses in-degree counts and a queue. Since we need to pick the smallest index when multiple nodes are available, I should use a priority queue (min-heap) instead of a regular queue. That way, each time we select the node with the smallest index that has zero in-degree.

Let me outline the steps:

1. Build the adjacency list for the graph.
2. Calculate the in-degree for each node.
3. Initialize a priority queue (min-heap) with all nodes that have in-degree zero.
4. Process nodes from the priority queue:
   a. Remove the smallest node.
   b. Add it to the result vector.
   c. For each neighbor, decrement their in-degree. If any becomes zero, add to the priority queue.
5. If the result vector's size is less than n, there's a cycle, return empty vector. Otherwise, return the result.

Now, for the code:

Include necessary headers: <vector>, <queue>, <priority_queue>, <algorithm>, <unordered_map> or <vector> for adjacency list.

Wait, since nodes are numbered 0 to n-1, maybe using a vector of vectors for adjacency list is efficient. So:

std::vector<std::vector<int>> adj(n);

Then, for each edge (u, v), add v to adj[u].

For in-degree, a vector<int> in_degree(n, 0). For each edge, increment in_degree[v] by 1.

Then, the priority queue. Since we want the smallest index first, we can use a priority_queue<int> where the top is the smallest. But the default priority queue is a max-heap, so we need to invert the comparison. Wait, in C++17, we can use a std::priority_queue with a comparator. So:

std::priority_queue<int, std::vector<int>, std::greater<int>> pq;

Yes, that way, the smallest element is popped first.

Initialize the pq with all nodes where in_degree[i] == 0.

Then process:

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

After processing, check if result.size() == n. If not, return empty vector. Else return result.

Edge cases: n=0? Well, if n is zero, the vector is empty. But according to the problem statement, nodes are 0..n-1, so if n=0, edges should be empty. The function would return empty vector, which is correct.

Testing for cycle: if after processing, the result has less than n elements, there's a cycle.

Now, code:

Include headers:

#include <vector>
#include <queue>
#include <algorithm>

Wait, we need to include <vector> for vectors, <queue> for priority_queue, and maybe <unordered_map> isn't needed since we're using vectors.

So the code:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    // Build adjacency list and in_degree
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    // Priority queue for nodes with in_degree 0
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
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

    if (result.size() != n) {
        return {};
    }
    return result;
}

Wait, but what if n is zero? Then the loop for edges is okay, and the pq is initialized with 0 elements. Then result is empty, and size is zero, which equals n, so returns empty vector. That's correct.

Another test case: n=3, edges [(1,0), (2,0)]. Then in_degree for 0 is 2, 1 and 2 are 0. PQ starts with 1 and 2. Since pq is min-heap, it picks 1 first. Then process 1's edges (0), decrement in_degree[0] to 1. Then pq has 2. Pop 2, process edges, decrement in_degree[0] to 0, push 0. Then result is [1,2,0]. Which is correct.

Another case with cycle: n=2, edges [(0,1), (1,0)]. in_degree for 0 and 1 are 1 each. PQ is empty initially. So result is empty, returns {}.

Yes, this should work.
</think>

```cpp
#include <vector>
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

    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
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

    return (result.size() == n) ? result : std::vector<int>();
}
```