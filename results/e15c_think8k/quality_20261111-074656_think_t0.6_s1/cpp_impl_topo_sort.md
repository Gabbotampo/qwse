<think>
Okay, I need to write a C++17 function called topo_sort that takes n and a list of edges, and returns a topological sort. If there's a cycle, return an empty vector. The nodes are 0 to n-1. And when there's a choice, pick the smallest index first. So the answer is unique. 

First, I remember that topological sorting can be done using Kahn's algorithm, which uses in-degree counts and a queue. That's probably the way to go here. Because with Kahn's algorithm, we can process nodes with in-degree zero, and when there's a choice, we pick the smallest index. 

So, the steps would be:

1. Build the adjacency list and in-degree array.
2. Use a priority queue (min-heap) to select the next node with in-degree zero. Because when there are multiple nodes with in-degree zero, we pick the smallest index first. 
3. Process each node by adding it to the result, then reducing the in-degree of its neighbors. If any neighbor's in-degree becomes zero, add it to the queue.
4. If the result's size is less than n, there's a cycle, return empty vector.

Let me think about the data structures. For the adjacency list, a vector of vectors. For in-degree, a vector of integers. 

Let's outline the steps:

Initialize adjacency list and in-degree array. For each edge (u, v), add v to adj[u], and increment in-degree[v] by 1.

Then, create a priority queue (min-heap) that holds nodes with in-degree zero. 

Wait, but in C++, the priority queue is a max-heap by default. So to make it a min-heap, we can use a comparator that reverses the order. Or use a priority_queue with a custom comparator. 

Yes, in C++17, we can use std::priority_queue with a lambda as the comparator. For example, the priority queue will store the nodes, and when we push, it will order them in ascending order. So for the queue, we can use a priority_queue<int> with the default comparator, which is a min-heap.

Wait, the priority_queue in C++ is a max-heap by default. Wait, no. Wait, the default is that the top is the largest element. So if we want a min-heap, we need to use a comparator that reverses the order. So for example, the priority_queue<int, vector<int>, greater<int>> would be a min-heap. 

Yes. So for our case, the queue should be a min-heap. So when we have multiple nodes with in-degree zero, we pick the smallest index first. 

So the steps:

Initialize the adjacency list and in-degree array. 

Then, for each node, check if in-degree is zero. Add them to the priority queue.

Then, while the queue is not empty:

- Pop the smallest node u.
- Add it to the result vector.
- For each neighbor v of u, decrement in-degree[v] by 1. If in-degree[v] becomes zero, add to the queue.

At the end, if the result's size is n, return it. Else, return empty vector.

Now, how to implement this in C++17.

First, include necessary headers. The function uses vectors, pairs, so we need <vector>, <queue>, <algorithm> for the priority queue. Also, <limits> maybe? Or not. 

The function will be:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {

    // create adjacency list and in-degree array
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    // priority queue for nodes with in_degree 0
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

Wait, but what about multiple edges? Like, if there are multiple edges from u to v, then in_degree[v] would be incremented multiple times. But that's correct. Because each edge contributes to the in-degree.

Testing for cycles: if after processing all possible nodes, the result has less than n elements, then there's a cycle.

Yes. So this should work.

Now, check for the case where multiple nodes are available. For example, if nodes 0 and 1 have in-degree zero. The priority queue will pick 0 first, since it's smaller. That's correct.

Now, include the headers. The function uses vector, pair, queue, and algorithm. So the headers needed are:

#include <vector>
#include <queue>
#include <algorithm>
#include <utility>

Wait, but the function uses std::priority_queue, which is in <queue>, and std::vector, which is in <vector>. Also, the edges are a vector of pairs, which is in <vector> and <utility> for pair.

So the headers needed are:

#include <vector>
#include <queue>
#include <algorithm>
#include <utility>

Wait, but maybe not. The function uses std::pair, which is in <utility>, but if the code is using the vector of pairs, then including <vector> and <utility> is needed. So the headers needed would be:

#include <vector>
#include <queue>
#include <utility>

But perhaps the code can include <vector> and <queue> and <algorithm> (for maybe something else, but not necessary here). 

But the code doesn't use any other headers. So the code will need to include those headers.

So the complete code would be:

#include <vector>
#include <queue>
#include <utility>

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

    return (result.size() == n) ? result : std::vector<int>();
}

Wait, but in C++17, the priority queue is okay. Also, the code uses std::greater<int> as the comparator. 

Yes. So this should work. 

Testing for a cycle: for example, if n=2 and edges are (0,1) and (1,0), then the in_degree for both is 1. So the queue is empty initially. So the result is empty vector. 

Another test case: n=3, edges (0,1), (0,2). Then in_degree is [0,1,1]. Initially, queue has 0. Process 0, add to result. Then process neighbors 1 and 2. Their in_degree becomes 0. So queue has 1 and 2. Since it's a min-heap, 1 is popped first. Then 2. So result is [0,1,2]. 

Another case: if edges are (0,1), (1,2), (2,0). Then in_degree is 1 for all. So queue is empty. So return empty vector. 

Yes. 

So the code should handle all cases. 

Now, the code should be enclosed in a single fenced code block. Also, the headers must be included. 

So the final code is as written above.
</think>

```cpp
#include <vector>
#include <queue>
#include <utility>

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

    return (result.size() == n) ? result : std::vector<int>();
}
```