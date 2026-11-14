<think>
Okay, I need to write a C++17 function for topological sorting. The function is called topo_sort and takes n (number of nodes) and a vector of edges. The nodes are numbered from 0 to n-1. Each edge is a pair (u, v) meaning u points to v. The output should be a topological order, and when there are multiple choices, pick the smallest index first. If there's a cycle, return an empty vector.

First, I remember that topological sort can be done using Kahn's algorithm, which uses in-degree counts and a queue. Since we need to pick the smallest index when there are multiple nodes with in-degree zero, we should use a priority queue (min-heap) instead of a regular queue. That way, the node with the smallest index is selected first.

So the steps would be:

1. Build the adjacency list for the graph.
2. Calculate the in-degree for each node.
3. Use a priority queue (min-heap) to process nodes with in-degree zero.
4. For each node processed, add it to the result vector, and decrease the in-degree of its neighbors. If any neighbor's in-degree becomes zero, add it to the priority queue.
5. If the result vector's size is less than n, there's a cycle, so return empty vector.

Let me think about the data structures. The adjacency list can be a vector of vectors. For each node, we have a list of its outgoing edges.

For the in-degree, a vector of integers, initialized to zero, and then incremented for each incoming edge.

Wait, for each edge (u, v), we add v to the adjacency list of u, and increment in-degree of v by 1.

Yes. Then the priority queue starts with all nodes with in-degree zero. Since we need to pick the smallest index first, the priority queue should be a min-heap.

In C++, the priority queue is a max-heap by default, but we can use a comparator to make it a min-heap. For example, std::priority_queue<int, std::vector<int>, std::greater<int>>.

So the steps in code:

- Create adjacency list: vector<vector<int>> adj(n).
- Create in_degree vector: vector<int>(n, 0).
- For each edge (u, v) in edges:
   - adj[u].push_back(v)
   - in_degree[v]++

Then, initialize the priority queue with all nodes where in_degree[i] == 0.

Then, while the queue is not empty:
   - Pop the smallest node (u)
   - Add to result
   - For each neighbor v in adj[u]:
      - decrement in_degree[v]
      - if in_degree[v] == 0, push to queue.

If the result size is less than n, return empty vector.

Now, what about handling multiple edges? For example, if there are two edges from u to v, then in_degree[v] would be incremented twice. But that's okay, since each edge contributes to the in-degree.

Now, the function returns a vector<int>. So the code would be:

Include headers: <vector>, <queue>, <algorithm> (for std::greater), and maybe <climits> or something else? Probably not needed.

Wait, for the priority queue, we need to include <queue> and <vector> for the vectors.

So the code outline:

#include <vector>
#include <queue>
#include <algorithm> // for std::greater

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    // build adjacency list and in_degree
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    // priority queue for min-heap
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

Wait, but what if there are multiple nodes with in-degree zero, but the priority queue picks the smallest each time. That's correct.

Testing for cycle: if after processing all possible nodes, the result has less than n elements, then there's a cycle.

This should handle all cases.

But let me think about an example.

For example, n=3, edges [(0,1), (0,2)]. Then in_degree for 0 is 0, 1 is 1, 2 is 1. The queue starts with 0. Process 0, add to result. Then for neighbors 1 and 2, decrement their in_degree to 0. So they are added to the queue. Then the next smallest is 1, then 2. So result is [0,1,2]. Which is correct.

Another example with cycle: n=2, edges [(0,1), (1,0)]. in_degree for 0 is 1, 1 is 1. Queue starts empty. So result is empty, which is correct.

Another case where multiple choices: say n=4, edges [(0,2), (0,3), (1,2)]. Then in_degree: 0:0, 1:0, 2:2, 3:1. Queue starts with 0 and 1. The priority queue will first take 0. Then process 0's edges: 2's in_degree becomes 1, 3's in_degree becomes 0. So 3 is added. Then the queue has 1 and 3. Next, take 1 (smallest). Then process 1's edges, 2's in_degree becomes 0. Add 2. Then queue has 3 and 2. Next take 2, then 3. So result is [0,1,2,3]. Which is correct.

So the code should work.

Now, include the necessary headers. The function uses vectors, priority queue, and algorithm for std::greater. So the headers needed are:

<vector>, <queue>, <algorithm>

So the code should be:

#include <vector>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    for (const auto& edge : edges) {
        adj[edge.first].push_back(edge.second);
        in_degree[edge.second]++;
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

    return (result.size() == n) ? result : std::vector<int>();
}

Wait, the return statement can be written as:

if (result.size() != n) return {};

But in the code above, it's written as return (result.size() == n) ? result : std::vector<int>(); which is equivalent.

But perhaps more readable as:

if (result.size() != n) {
    return {};
}
return result;

Either way is fine.

So the code should be correct.

Now, check for possible errors. For example, when n is zero? Well, the problem says nodes are 0..n-1, so n must be at least 1? But the function can handle n=0, but probably the input ensures n >= 1. But the code is okay.

Another thing: the edges can have multiple edges between same nodes, but that's handled correctly because in_degree is incremented each time.

So this should work.
</think>

```cpp
#include <vector>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    for (const auto& edge : edges) {
        adj[edge.first].push_back(edge.second);
        in_degree[edge.second]++;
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

    if (result.size() != n) {
        return {};
    }
    return result;
}
```