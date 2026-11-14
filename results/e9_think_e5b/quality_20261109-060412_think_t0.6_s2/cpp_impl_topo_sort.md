<think>
Okay, I need to write a C++17 function called topo_sort that takes the number of nodes n and a vector of edges, then returns a topological order. The rules are that when multiple nodes are available, pick the smallest index first. If there's a cycle, return an empty vector.

First, I remember that topological sorting can be done using Kahn's algorithm, which uses in-degree tracking and a queue. Since we need to pick the smallest index when there are multiple choices, the queue should be a priority queue (min-heap) instead of a regular queue. That way, the node with the smallest index is processed first.

So the steps would be:

1. Build the adjacency list for the graph.
2. Calculate the in-degree for each node.
3. Use a priority queue (min-heap) to process nodes with in-degree zero.
4. For each node processed, add it to the result vector, then decrease the in-degree of its neighbors. If any neighbor's in-degree becomes zero, add it to the queue.
5. If the result vector's size is less than n, there's a cycle, return empty vector.

Let me think about the data structures. The adjacency list can be a vector of vectors. For each node, we have a list of its outgoing edges.

Wait, for the in-degree, we can have a vector of integers. For each edge u->v, we increment in_degree[v] by 1.

Now, the priority queue. In C++, the standard priority queue is a max-heap by default. To make it a min-heap, we can use a std::priority_queue with a comparator that reverses the order. Or use a std::priority_queue<int, vector<int>, greater<int>>.

Yes. So the initial queue will have all nodes with in_degree zero. Since we want the smallest index first, the priority queue will take care of that.

Let me outline the code:

- The function takes n and edges. We need to create the adjacency list and in_degree array.

So:

vector<vector<int>> adj(n);
vector<int> in_degree(n, 0);

for each edge in edges:
    u = edge.first
    v = edge.second
    adj[u].push_back(v);
    in_degree[v]++;

Then, create a priority queue (min-heap) of nodes with in_degree zero.

Wait, but initially, we need to check all nodes. So loop through all nodes from 0 to n-1, and if in_degree[i] is zero, push to the queue.

Once the queue is built, process each node:

result vector.

while the queue is not empty:
    pop the smallest node u.
    add to result.
    for each neighbor v in adj[u]:
        in_degree[v] -= 1;
        if in_degree[v] == 0:
            push to queue.

If the result's size is not equal to n, then there's a cycle, return empty vector.

So, the code structure would be:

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
    std::priority_queue<int, std::vector<int>, std to greater<int>> q;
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

Wait, but wait: the priority queue is a min-heap, so when we push nodes, the smallest is popped first. That's correct.

But what about the order in which nodes are added to the queue? For example, if two nodes have in_degree zero, the one with smaller index is processed first. Since the priority queue is a min-heap, that's handled.

But let me check: when you push multiple nodes into the priority queue, the smallest is popped first. So yes, that's correct.

Now, the headers needed. The function uses vector, pair, priority_queue. So the headers needed are:

#include <vector>
#include <queue>
#include <algorithm> ?

Wait, the priority queue is from <queue>, and the vector is from <vector>. Also, the edges are a vector of pairs, so we need <utility> for pair.

So the headers needed are:

#include <vector>
#include <queue>
#include <utility>

But the code should include those headers.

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

    return (result.size() == n) ? result : std::vector<int>{};
}

Wait, but the return statement can be written as:

return (result.size() == n) ? result : std::vector<int>{};

But in C++17, that's okay.

Testing for cycle: if after processing all possible nodes, the result has less than n elements, then there's a cycle.

Yes.

Now, check for possible errors. For example, what if n is zero? Well, the problem says nodes are 0..n-1, so n is at least 1? Well, the function can handle n=0, but maybe the problem expects n >=1. But the code should handle it.

Another thing: the edges can have multiple edges between the same nodes. For example, two edges u->v. But in_degree[v] would be incremented twice, which is correct.

What about a node with no incoming edges but no outgoing? It would be processed first.

Yes.

So this code should work.

Now, the code needs to be in a single fenced code block, including all headers and the function.

So the code is:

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

    return (result.size() == n) ? result : std::vector<int>{};
}

Yes. That should be the correct code.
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

    return (result.size() == n) ? result : std::vector<int>{};
}
```