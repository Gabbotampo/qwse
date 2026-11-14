<think>
Okay, I need to write a C++17 function for topological sorting. The function is called topo_sort, which takes n (number of nodes) and a vector of edges. The nodes are 0 to n-1. The edges are directed, and for each step, when there are multiple nodes with in-degree zero, we pick the smallest index first. If there's a cycle, return an empty vector.

First, I remember that topological sort can be done with Kahn's algorithm, which uses a queue. The key is to process nodes with in-degree zero, and for each step, choose the smallest index.

So, the steps would be:

1. Build the adjacency list and in-degree array.
2. Initialize a priority queue (min-heap) with all nodes having in-degree zero.
3. While the queue is not empty:
   a. Pop the smallest node (since it's a priority queue).
   b. Add it to the result.
   c. For each neighbor, decrement their in-degree. If any neighbor's in-degree becomes zero, add it to the queue.
4. If the result's size is not n, there's a cycle, return empty vector.

Now, for the data structures:

- Adjacency list: a vector of vectors. For each node, list of outgoing edges.
- In-degree: a vector of integers, initialized to zero. For each edge u->v, increment in_degree[v] by 1.

Implementing the priority queue: in C++, the standard library has a priority_queue, but by default it's a max-heap. To make it a min-heap, we can use a comparator function. So, the queue should be a priority_queue<int, vector<int>, greater<int>>.

Let me outline the code:

Function signature: std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges)

Inside the function:

- Create adjacency list: vector<vector<int>> adj(n);
- Create in_degree vector: vector<int> in_degree(n, 0);
- For each edge in edges:
   - u and v are the pair's elements.
   - adj[u].push_back(v);
   - in_degree[v] += 1;

Then, create a priority queue (min-heap) for nodes with in_degree zero.

Initialize the queue by checking each node's in_degree. For each node i from 0 to n-1, if in_degree[i] == 0, push to queue.

Then, process the queue:

result vector<int> res;

while (!queue.empty()) {
   int u = queue.top();
   queue.pop();
   res.push_back(u);
   for (int v : adj[u]) {
      in_degree[v]--;
      if (in_degree[v] == 0)
         queue.push(v);
   }
}

After processing, check if res.size() == n. If yes, return res; else, return empty vector.

Now, headers needed: <vector>, <queue>, <algorithm> for priority queue and vector operations.

Wait, for the priority queue, we need to include <queue> and use std::priority_queue.

So, the code will include:

#include <vector>
#include <queue>
#include <algorithm>

But in the function, the code will be:

Implementing all that.

Now, test case: for example, if n=3, edges are (0,1), (0,2), then in_degree for 1 and 2 is 1, 0 for 0. Queue starts with 0. Process 0, add to res. Then process its neighbors 1 and 2. Decrement their in_degree. For 1, in_degree becomes 0, push to queue. For 2, in to 0, push. Now queue has 1 and 2. Since priority queue is min-heap, next is 1. Process, add to res. Then process its neighbors (none). Then next is 2. Process. res is [0,1,2], correct.

Another case with cycle: n=2, edges (0,1), (1,0). in_degree for 0 and 1 is 1 each. Queue starts empty. So res is empty, return empty vector.

Now, code:

Implementing all that.

Now, code:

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
    
    std::vector<int> res;
    while (!q.empty()) {
        int u = q.top();
        q.pop();
        res.push_back(u);
        for (int v : adj[u]) {
            if (--in_degree[v] == 0) {
                q.push(v);
            }
        }
    }
    
    return res.size() == n ? res : std::vector<int>();
}

Wait, in the loop, when we process u, we iterate through adj[u], and for each v, decrement in_degree[v]. If after decrement, in_degree[v] is zero, add to queue.

Yes.

Now, check for the case where res.size() is not n, meaning there's a cycle.

Yes.

So, the code should be correct.

Now, the headers needed are <vector>, <queue>, and <algorithm>? Well, for std::priority_queue, we need <queue>, and for the vector, <vector>. The algorithm header is not needed here, except for std::min or others, but in this code, it's not used. So, the headers are:

#include <vector>
#include <queue>

But the code uses std::vector, std::priority_queue, etc.

So the code should be correct.

Now, write the code in a single fenced block.
</think>

```cpp
#include <vector>
#include <queue>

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
    
    std::vector<int> res;
    while (!q.empty()) {
        int u = q.top();
        q.pop();
        res.push_back(u);
        for (int v : adj[u]) {
            if (--in_degree[v] == 0) {
                q.push(v);
            }
        }
    }
    
    return res.size() == n ? res : std::vector<int>();
}
```