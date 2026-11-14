<think>
Okay, I need to write a C++17 function called topo_sort that takes n and a vector of edges, and returns a topological order. The nodes are numbered from 0 to n-1. The key points are: when there are multiple nodes with in-degree zero, pick the smallest index first. If there's a cycle, return an empty vector.

First, I remember that topological sorting can be done using Kahn's algorithm, which is a BFS approach. The idea is to process nodes with in-degree zero, and reduce the in-degree of their neighbors. The priority here is to always pick the smallest index node when there are multiple options. So, instead of a regular queue, I should use a priority queue (like a min-heap) to select the smallest node each time.

Let me outline the steps:

1. Build the adjacency list and in-degree array.
   - For each node, keep a list of its outgoing edges (neighbors).
   - Also, track the in-degree of each node.

2. Initialize a priority queue (min-heap) with all nodes that have in-degree zero.

3. While the priority queue is not empty:
   - Extract the node with the smallest index (since it's a min-heap).
   - Add it to the result vector.
   - For each neighbor of this node, decrease their in-degree by one.
   - If any neighbor's in-degree becomes zero, add it to the priority queue.

4. If the result vector's size is not equal to n, then there's a cycle. Return empty vector.

Now, the data structures. The adjacency list can be a vector of vectors. The in-degree can be a vector of integers.

Wait, for the priority queue, in C++, the standard library's priority queue is a max-heap by default. So to make it a min-heap, I need to use a std::priority_queue with a comparator that reverses the order. Or, perhaps use a std::priority_queue<int> where the default is min-heap. Wait, no, the default is max-heap. Wait, the priority_queue in C++ is a max-heap by default. So to get a min-heap, I need to provide a comparator that reverses the order. For example, using std::priority_queue<int, std::vector<int>, std::greater<int>>.

Yes. So, in the code, the priority queue will be a min-heap, so that each time we extract the smallest node.

Now, let's think about the steps in code.

First, create adjacency list and in-degree array.

Initialize adjacency list as a vector of vectors. For each edge (u, v), add v to adjacency[u]. Also, for each edge, increment in-degree[v] by 1.

Then, create a priority queue (min-heap) with all nodes with in-degree zero.

Wait, but initially, we need to check which nodes have in-degree zero. So loop through all nodes from 0 to n-1, and if in_degree[i] is zero, push to the priority queue.

Then, process the queue:

While the queue is not empty:

- Pop the smallest node u.

- Add to result.

- For each neighbor v in adjacency[u], decrease in_degree[v] by 1. If in_degree[v] becomes zero, push to the queue.

At the end, check if the result's size is n. If not, there's a cycle.

Now, code structure:

The function is called topo_sort, returns a vector<int>.

Include necessary headers: <vector>, <queue>, <algorithm>, <functional> for priority queue.

Wait, the headers needed are:

- <vector> for the vectors.

- <queue> for the priority queue.

- <algorithm> for maybe some functions, but maybe not needed.

Wait, the priority queue is implemented via std::priority_queue, which is in <queue>.

So, the code would have:

#include <vector>
#include <queue>
#include <functional> // for std::greater

But perhaps in C++17, the standard headers are sufficient.

Now, code:

Inside the function:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {

    // Build adjacency list and in-degree array
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    // Priority queue (min-heap)
    std::priority_queue<int, std::vector<int>, std to greater<int>> q;

    // Initialize queue with nodes with in_degree 0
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

    // Check if result has all n nodes
    if (result.size() != n) {
        return {};
    }

    return result;
}

Wait, but the priority queue is a min-heap. So when we push nodes, the smallest is popped first. That's correct.

Let me test with a sample case.

Sample case 1: n=3, edges are (0,1), (0,2). The in_degree for 0 is 0, 1 and 2 have in_degree 1. Initially, queue has 0. Pop 0, add to result. Then process its neighbors 1 and 2. Their in_degree becomes 0. So queue now has 1 and 2. The next pop is 1 (since min-heap), then 2. Result is [0,1,2]. Which is correct.

Another sample: n=2, edges (0,1), (1,0). Then in_degree for 0 is 1, 1 is 1. Initially, queue is empty. So result is empty. So returns empty vector. Correct.

Another case: n=3, edges (0,1), (1,2). Then in_degree is 0:0, 1:1, 2:1. Initially queue has 0. Pop 0, add to result. Then process 1, in_degree becomes 0. Push 1. Then pop 1, add to result. Then process 2, in_degree becomes 0. Push 2. Pop 2. Result is [0,1,2]. Correct.

Another case where there are multiple options. Like n=3, edges (0,2), (1,2). So in_degree for 0:0, 1:0, 2:2. Initially, queue has 0 and 1. The priority queue will pop 0 first. Then after processing 0, in_degree for 2 is 1. Then queue has 1. Pop 1, process, in_degree for 2 becomes 0. Push 2. Then pop 2. Result is [0,1,2]. Which is correct.

So the code seems to handle that.

Now, the code uses a priority queue with a greater comparator, which makes it a min-heap.

Yes.

Now, the code is in C++17. The headers needed are:

#include <vector>
#include <queue>
#include <functional> // for std::greater

But in the code, the function is written as part of the code. So the code must include these headers.

So the complete code is:

#include <vector>
#include <queue>
#include <functional>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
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

Wait, but the return statement can be written as:

if (result.size() != n) return {};

But in code, the return is written as:

return (result.size() == n) ? result : std::vector<int>{};

Alternatively, the code can check after the loop.

Yes.

Now, the code is correct. Let me check the headers. The function uses std::vector, std::pair, std::priority_queue. So the headers are included.

So the code should be correct.
</think>

```cpp
#include <vector>
#include <queue>
#include <functional>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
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