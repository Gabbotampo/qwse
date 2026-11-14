<think>
Okay, I need to write a C++17 function for topological sorting. The function is called topo_sort, takes n and edges, returns a vector of ints. The nodes are 0..n-1. The edges are directed. The topological order should pick the smallest index first when there are multiple options. If there's a cycle, return empty vector.

First, I remember that topological sort can be done with Kahn's algorithm, which uses in-degree counts and a queue. The idea is to process nodes with in-degree zero, add them to the order, and reduce the in-degree of their neighbors. If the order's size is less than n, there's a cycle.

So, steps for Kahn's algorithm:

1. Build adjacency list and in-degree array.
2. Initialize a priority queue (min-heap) with nodes having in-degree zero. Since we need to pick the smallest index first, a priority queue (min-heap) is suitable.
3. While the queue is not empty:
   a. Pop the smallest node.
   b. Add it to the result.
   c. For each neighbor, decrement their in-degree. If any in-degree becomes zero, add to the queue.
4. If the result's size is n, return it; else, return empty.

So, for the implementation:

- The adjacency list can be a vector of vectors. For each node, store its neighbors.
- The in-degree array is a vector of ints, initialized to 0. For each edge u->v, increment in_degree[v] by 1.
- Use a priority queue (std::priority_queue) which is a max-heap by default. Wait, but we need a min-heap. So, in C++, we can use a priority queue with a comparator that reverses the order. Like std::priority_queue<int, std::vector<int>, std::greater<int>>.

Wait, the standard priority queue is a max-heap. So to get a min-heap, we need to use the greater comparator.

So, the queue will hold nodes with in-degree zero, and we process them in order of smallest index first.

Now, for the code structure:

Headers needed: <vector>, <queue>, <algorithm> for std::priority_queue, and <functional> for the comparator. Also, <stdexcept> maybe for exceptions, but the problem doesn't mention them.

Implementing:

Function topo_sort:

Parameters: int n, const vector<pair<int, int>>& edges.

First, build adjacency list and in_degree.

Initialize adj as vector<vector<int>> with n elements, each empty.

in_degree is a vector<int> of size n, initialized to 0.

For each edge (u, v) in edges:

   adj[u].push_back(v);
   in_degree[v]++;

Then, create a priority queue (min-heap) for nodes with in_degree 0.

Initialize the queue with all nodes where in_degree[i] == 0.

Then, process the queue:

result vector.

while queue not empty:

   pop the smallest node u.

   add to result.

   for each neighbor v in adj[u]:

      in_degree[v]--;

      if in_degree[v] == 0:

          push to queue.

If the result's size is n, return it. Else, return empty.

Now, code:

Implementing in C++17.

Include headers:

#include <vector>
#include <queue>
#include <algorithm>
#include <functional>

But the function is supposed to be in a code block. The function is:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {

   // code here

}

So, inside the function:

Create adjacency list and in_degree.

adj is vector<vector<int>> adj(n);

in_degree is vector<int> in_degree(n, 0);

for (const auto& edge : edges) {
    int u = edge.first;
    int v = edge.second;
    adj[u].push_back(v);
    in_degree[v]++;
}

Then, the priority queue.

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

if (result.size() == n) {
    return result;
} else {
    return {};
}

Wait, but what about if there are multiple nodes with in_degree zero? The priority queue ensures that the smallest is picked first.

Yes.

Now, test cases.

For example, if n=3, edges are (0,1), (0,2). The in_degree for 0 is 0, 1 is 1, 2 is 1. The queue starts with 0. Process 0, add to result. Then process its neighbors 1 and 2. Their in_degree becomes 0. So queue has 1 and 2. Next, the queue will pop 1 (smaller index), then 2. Result is [0,1,2].

Another case with cycle: n=2, edges (0,1), (1,0). in_degree for 0 and 1 are 1. So queue starts empty. result is empty, returns empty vector.

Another case: n=3, edges (0,1), (1,2). The queue starts with 0. Process 0, then 1, then 2. Result is [0,1,2].

Another case where multiple choices: n=4, edges (0,2), (0,3), (1,2), (1,3). The in_degree for 0:0, 1:0, 2:2, 3:2. The queue starts with 0 and 1. The priority queue will process 0 first. Then 1. Then after processing 0, 2's in_degree is 1, 3's is 1. Then processing 1, 2's in_degree becomes 0, 3's becomes 0. So queue has 2 and 3. Process 2, then 3. Result is [0,1,2,3].

Yes.

So the code should handle that.

Now, code:

Need to include headers. The function will need:

#include <vector>
#include <queue>
#include <functional>

But the function is written as part of the code block. The code block should include all necessary headers.

So the complete code:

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

Wait, the return statement can be written as:

return (result.size() == n) ? result : std::vector<int>{};

Yes.

Now, check for the case when n=0? Well, the problem says nodes are 0..n-1, so n is at least 1? Well, the function can handle n=0, but the problem probably assumes n >=1. But the code handles it.

So the code should be correct.

Now, check for the headers: the code includes <vector>, <queue>, <functional> for the priority queue's comparator.

Yes.

So the complete code is as written.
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