<think>
Okay, I need to write a C++17 function called topo_sort that takes the number of nodes n and a vector of edges, then returns a topological order. The rules are that when multiple nodes are available, pick the smallest index first. If there's a cycle, return an empty vector.

First, I remember that topological sorting can be done using Kahn's algorithm, which uses in-degree counts and a queue. The key here is to always pick the node with the smallest index when there are multiple choices. So, instead of a regular queue, maybe a priority queue (like a min-heap) would work. Because when there are multiple nodes with in-degree zero, we select the smallest one first.

Let me think about the steps:

1. Build the adjacency list for the graph and compute the in-degree for each node.
2. Initialize a priority queue (min-heap) with all nodes that have in-degree zero.
3. While the queue is not empty:
   a. Pop the smallest node (u).
   b. Add it to the result list.
   c. For each neighbor v of u, decrease their in-degree by one. If any of those in-degrees become zero, add them to the queue.
4. If the result list has exactly n nodes, return it. Otherwise, there's a cycle, return empty vector.

Wait, but how to implement the priority queue? In C++, the standard library has a priority_queue, which by default is a max-heap. So to make it a min-heap, I need to use a comparator that reverses the order. For example, using std::priority_queue<int, std::vector<int>, std::greater<int>>.

Yes. So the priority queue will always give the smallest available node.

Now, let's outline the data structures:

- Adjacency list: a vector of vectors. For each node u, adj[u] contains all the nodes that u points to (i.e., the outgoing edges).
- In-degree array: a vector of integers, where in_degree[i] is the number of incoming edges to node i.

So for each edge (u, v), we add v to adj[u], and increment in_degree[v] by 1.

Now, the steps:

Initialize the priority queue with all nodes where in_degree[i] is zero.

Then, process nodes as described.

Let me think about the code structure.

The function signature is:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges);

So, inside the function, first, create the adjacency list and in_degree array.

Wait, for the adjacency list, since the edges are directed, for each edge (u, v), we add v to adj[u]. The in_degree for v is incremented by 1.

So:

std::vector<std::vector<int>> adj(n);
std::vector<int> in_degree(n, 0);

for (const auto& edge : edges) {
    int u = edge.first;
    int v = edge.second;
    adj[u].push_back(v);
    in_degree[v]++;
}

Then, the priority queue. Let's use a priority_queue with a min-heap.

std::priority_queue<int, std::vector<int>, std to greater<int>> q;

Wait, but in C++, the priority_queue is a max-heap by default. So to get a min-heap, we need to use std::greater as the comparator.

So, the queue will hold the nodes with in_degree zero. Initially, we add all such nodes.

Wait, but how do we check for in_degree zero? For each node i from 0 to n-1, if in_degree[i] == 0, push to the queue.

Once that's done, process the queue.

Now, the result vector.

std::vector<int> result;

Then, while the queue is not empty:

int u = q.top();
q.pop();
result.push_back(u);

Then, for each neighbor v in adj[u], decrement in_degree[v] by 1. If in_degree[v] becomes zero, push to the queue.

Wait, but for each neighbor, we need to check if after decrementing, the in_degree is zero. So:

for (int v : adj[u]) {
    in_degree[v]--;
    if (in_degree[v] == 0) {
        q.push(v);
    }
}

But wait, the order in which we process the neighbors might affect the order of insertion into the queue. However, since the queue is a priority queue, the next node to be processed is the smallest available, so that's handled.

But what about multiple nodes being added to the queue? For example, if two nodes have in_degree zero, they are added to the queue, and the next pop will take the smallest.

This should satisfy the condition of choosing the smallest index first.

Now, after processing all nodes, if the result's size is n, then it's a valid topological order. Otherwise, there's a cycle.

So, return result if size is n, else empty vector.

So putting it all together.

Now, the code:

#include <vector>
#include <queue>
#include <algorithm>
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

    if (result.size() == n) {
        return result;
    } else {
        return {};
    }
}

Wait, but what about the order in which the nodes are added to the queue? For example, if two nodes are added, the priority queue will ensure that the smallest is popped first. So this should handle the selection of the smallest index first.

Testing for a cycle: if after processing all possible nodes, the result has less than n elements, then there's a cycle.

Yes.

But what about multiple edges? For example, if there are two edges from u to v, then in_degree[v] is incremented twice. So when u is processed, in_degree[v] is decremented twice, which would be correct.

Now, the headers: we need to include <vector>, <queue>, <algorithm> (for std::greater?), and <functional> for the comparator. Wait, the std::priority_queue uses a comparator. The standard headers for that are <queue> and <functional>?

Yes. Because the comparator is a function object. So including <queue> and <functional> is needed.

Wait, in C++17, the headers are included. So the code should include:

#include <vector>
#include <queue>
#include <functional>

But the code may need to include <algorithm> for std::greater? Or is it included via <functional>?

Well, std::greater is in the <functional> header. So including <functional> is needed.

So the code should have those includes.

So the code is as written above.

But wait, the function is supposed to return a vector<int>, and the code does that.

Now, test case:

For example, n=3, edges = { (0,1), (0,2), (1,2) }, then the in_degree for 0 is 0, 1 is 1 (from 0), 2 is 2 (from 0 and 1). The initial queue has 0. Process 0, then decrement in_degree of 1 and 2. Now, in_degree for 1 is 0, so add to queue. Then process 1, then decrement in_degree of 2 (now 1). Then queue is empty. Then process 2. So the result is [0,1,2], which is correct.

Another case with cycle: n=2, edges = { (0,1), (1,0) }, then in_degree for 0 is 1, 1 is 1. Initial queue is empty. So result is empty.

Yes.

So this code should work.

Now, the code needs to be written as a single code block, including all necessary headers. The function is written as required.

So the final code is:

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

But in C++17, that's acceptable.

So this should be the code. Let me check the headers. The code includes <vector>, <queue>, and <functional> for the priority queue's comparator.

Yes.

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