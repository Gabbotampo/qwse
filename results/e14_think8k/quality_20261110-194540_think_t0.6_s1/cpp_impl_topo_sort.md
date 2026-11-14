<think>
Okay, I need to write a C++17 function for topological sorting. The function is called topo_sort, which takes n (number of nodes) and a vector of edges. The nodes are 0 to n-1. The edges are directed, and the output should be a topological order. If there's a cycle, return empty vector. Also, when multiple nodes are available, pick the smallest index first, ensuring a unique answer.

First, I remember that topological sort can be done using Kahn's algorithm, which uses in-degree counts and a queue. The key here is to always pick the smallest node available, which suggests using a priority queue (min-heap) instead of a regular queue.

So the steps would be:

1. Initialize in-degree array for each node.
2. Build adjacency list for the graph.
3. Use a priority queue (min-heap) to process nodes with in-degree 0.
4. While the queue is not empty:
   a. Extract the smallest node u.
   b. Add it to the result vector.
   c. For each neighbor v of u, decrease their in-degree by 1.
   d. If any in-degree becomes 0, add to the queue.
5. If the result vector's size is not n, then there's a cycle, return empty vector.

Now, let's think about the data structures.

For the adjacency list, a vector of vectors would work. For each node u, adj[u] contains all the nodes it points to (v).

In-degree can be a vector of integers.

The priority queue can be a std::priority_queue<int>, which by default is a max-heap. Wait, but we need a min-heap. Oh right, in C++ the priority_queue is a max-heap by default. To make it a min-heap, we can use a comparator. So, we can use a priority_queue with a custom comparator, or use a std::set which is ordered, but for efficiency, priority_queue is better.

Wait, for the priority queue, since we need to always pick the smallest node first, we can use a priority_queue<int> with the default comparator (which is max-heap) but then we can use a min-heap by using a reverse comparator. Wait, no. The standard priority_queue can be made into a min-heap by using a std to sort in ascending order. How?

In C++17, the priority_queue can be constructed with a comparator. So, we can use a priority_queue<int, vector<int>, greater<int>> which is a min-heap.

Yes. So, the queue will process nodes in order of smallest first.

Now, the steps in code:

Initialize in_degree as a vector of size n, all zeros.

For each edge (u, v), we add v to adj[u], and increment in_degree[v] by 1.

Then, initialize the priority queue with all nodes with in_degree 0.

Then, process the queue:

result vector.

while queue not empty:

   u = queue.top() (which is the smallest node)

   queue.pop()

   add u to result.

   for each neighbor v in adj[u]:

      in_degree[v] -= 1

      if in_degree[v] == 0:

          push to queue.

At the end, if result.size() == n, return it, else return empty.

Now, handling the priority queue.

Implementing that in C++.

Now, include headers:

We need <vector>, <queue>, <algorithm> for the priority queue.

Also, the function returns a vector<int>.

Now, code:

Function signature:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges);

Implement:

Inside the function:

- Create adjacency list: vector<vector<int>> adj(n);

- in_degree: vector<int>(n, 0);

- For each edge in edges:

   u = edge.first, v = edge.second.

   adj[u].push_back(v);

   in_degree[v] += 1;

- priority queue: std::priority_queue<int, std::vector<int>, std::greater<int>> q;

- for (int i = 0; i < n; ++i) {

   if (in_degree[i] == 0) q.push(i);

}

- result vector: std::vector<int> result;

- while (!q.empty()) {

   int u = q.top();

   q.pop();

   result.push_back(u);

   for (int v : adj[u]) {

      in_degree[v] -= 1;

      if (in_degree[v] == 0) q.push(v);

   }

}

- if (result.size() == n) return result;

- else return empty vector.

Now, test case: for example, n=3, edges (0,1), (1,2). The topo sort should be 0,1,2. If edges (0,1), (1,0), then cycle, return empty.

Edge cases: n=1, no edges. Then result is [0].

Another case: n=2, edges (0,1), (1,0) → cycle → empty.

Now, code:

Implementing that.

Need to include headers:

#include <vector>
#include <queue>
#include <algorithm>

But the function is in a namespace, so the code should be:

So, the complete code:

#include <vector>
#include <queue>
#include <algorithm>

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

Wait, in C++17, the return statement can be written as return (result.size() == n) ? result : std::vector<int>{};

Yes.

Now, check for correctness.

Yes. The priority queue ensures that the smallest node is selected first. Each time a node is processed, its neighbors have their in_degree decremented. If any in_degree reaches zero, they are added to the queue.

If the result has size n, then it's a valid topological sort. Else, there's a cycle.

This should handle all cases.

Now, code is written. Now, check for headers. The code includes <vector>, <queue>, <algorithm> (for the std::greater? Well, the priority queue uses the comparator, which is std::greater<int>).

Yes.

So the code should be correct.
</think>

```cpp
#include <vector>
#include <queue>
#include <algorithm>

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