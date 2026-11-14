<think>
Okay, I need to write a C++17 function called topo_sort that takes n and a list of edges, and returns a topological sort. If there's a cycle, return an empty vector. The nodes are 0 to n-1. And when there are multiple choices, pick the smallest index first. So the result is unique.

First, I remember that topological sorting can be done using Kahn's algorithm, which uses in-degrees and a queue. That's probably the way to go here. Because with Kahn's algorithm, we can process nodes with in-degree zero, and when there are multiple, we pick the smallest index first. That aligns with the problem's requirement.

So the steps would be:

1. Build the adjacency list for the graph.
2. Compute in-degrees for each node.
3. Use a priority queue (min-heap) to process nodes with in-degree zero. Because when multiple nodes are available, the smallest index is chosen first.
4. While the queue is not empty:
   a. Extract the smallest node.
   b. Add it to the result.
   c. For each neighbor, decrease their in-degree by 1. If any in-degree becomes zero, add them to the queue.
5. If the result's size is less than n, there's a cycle, return empty vector.

So, first, I need to include the necessary headers. The function uses vectors, pairs, and priority queue. So headers like <vector>, <queue>, <algorithm>, and <stdexcept> for exceptions? Or maybe not. Also, for the priority queue, we need to use a min-heap, which in C++ is achieved by using a priority_queue with a custom comparator. Wait, the default priority queue in C++ is a max-heap. So to make it a min-heap, we can use a comparator that reverses the order.

Wait, the priority_queue in C++ is a max-heap by default. So for a min-heap, we can use a vector and the priority_queue with a comparator that takes the reverse order. So for the queue, we can use a priority_queue<int> with a comparator that compares in reverse order. Wait, no. The priority_queue's constructor allows a comparator. So for a min-heap, we can use std::priority_queue<int, std::vector<int>, std::greater<int>>.

Yes. So the queue will hold the nodes with in-degree zero, and we process the smallest first.

Now, for the adjacency list: we can create a vector of vectors. For each edge u->v, we add v to adj[u].

For in-degrees: a vector of size n, initialized to 0. For each edge u->v, increment in_degree[v] by 1.

Then, initialize the priority queue with all nodes with in_degree zero.

Then, process each node:

- while queue not empty:
   - pop the smallest node u
   - add to result
   - for each neighbor v in adj[u], decrement in_degree[v] by 1. If in_degree[v] becomes zero, push to queue.

At the end, if the result's size is n, return it, else return empty.

Now, implement this in C++17.

So, the function signature is:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges);

Headers needed: <vector>, <queue>, <algorithm> for the priority queue and vector operations.

Now, code steps:

- Create adjacency list: std::vector<std::vector<int>> adj(n);
- Create in_degree vector: std::vector<int> in_degree(n, 0);
- For each edge (u, v) in edges:
   adj[u].push_back(v);
   in_degree[v]++;

- Initialize the priority queue. For each node i from 0 to n-1, if in_degree[i] == 0, push to queue.

- Create result vector.

- while queue not empty:
   - pop u (smallest)
   - add to result
   - for each v in adj[u]:
      in_degree[v]--;
      if in_degree[v] == 0, push to queue.

- if result.size() == n, return it, else return empty.

Now, implement this.

Potential issues:

- Handling the priority queue correctly. The priority queue is a min-heap, so when we push nodes with in_degree zero, the smallest is popped first.

Edge cases: n=0? Well, the problem says nodes are 0..n-1, so n=0 would have no nodes. But the function is called with n, so maybe n can be 0. But the code would handle it.

Test case: if there is a cycle, the result size will be less than n, so return empty.

Now, code:

Include headers:

#include <vector>
#include <queue>
#include <algorithm>
#include <utility>

But the function is in a code block, so the headers need to be included.

Now, the function:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    
    for (const auto& e : edges) {
        int u = e.first;
        int v = e.second;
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

Wait, that's the code. Let me check for possible errors.

Yes, the priority queue is a min-heap, so the smallest node is processed first. For each edge, the adjacency list is built. The in_degree is computed correctly. Then, the queue is initialized with all nodes with in_degree zero. Then, process each node, and for each neighbor, decrease in_degree and add to queue if zero.

If the result size is n, return it, else return empty.

Yes. That should work.

Now, the headers needed are:

- <vector> for vectors
- <queue> for priority_queue
- <algorithm> for std::greater? Or is it included in <queue>? Well, the priority_queue uses the comparator, which is std::greater<int> for min-heap.

So the code should include:

#include <vector>
#include <queue>
#include <algorithm>

But the function is written in C++17, so the code is okay.

So the complete code is:

#include <vector>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    
    for (const auto& e : edges) {
        int u = e.first;
        int v = e.second;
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

Yes, that should be correct. Now, check for when there are multiple nodes with in_degree zero. The priority queue will pick the smallest one first, ensuring the correct order.

For example, if nodes 1 and 0 are available, 0 is chosen first.

Yes, because the priority queue is a min-heap.

So this code should handle all cases.
</think>

```cpp
#include <vector>
#include <queue>
#include <algorithm>

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);
    
    for (const auto& e : edges) {
        int u = e.first;
        int v = e.second;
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