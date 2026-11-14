<think>
Okay, I need to write a C++17 function for topological sorting. Let's think about how to approach this.

The function signature is given: std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges). The nodes are numbered from 0 to n-1. Each pair (u, v) represents a directed edge u -> v. The output should be a topological order. If there's a cycle, return an empty vector.

Topological sort can be done using Kahn's algorithm or DFS-based approach. Since the problem mentions that when multiple nodes are available, we should pick the smallest index first, which suggests that we need to use a priority queue (like a min-heap) to select the next node with the smallest index. That's probably the way to go here.

Let me outline the steps for Kahn's algorithm:

1. Calculate in-degree for each node.
2. Initialize a priority queue (min-heap) with all nodes having in-degree zero.
3. While the queue is not empty:
   a. Pop the smallest node (u).
   b. Add it to the result vector.
   c. For each neighbor v of u, decrease their in-degree by 1. If any of them becomes zero, add to the queue.
4. If the result vector's size is not equal to n, there's a cycle.

So, first, I need to build an adjacency list. Then, compute in-degrees. Then use a priority queue.

Let me think about data structures. For adjacency list, a vector of vectors. For in-degree, a vector of integers.

Wait, the edges are given as a vector of pairs. So for each edge (u, v), we add an entry to the adjacency list for u, pointing to v. Then, for each edge, we increment the in-degree of v by 1.

So, the steps in code:

- Create adjacency list: vector<vector<int>> adj(n), where adj[u] contains all the nodes that u points to.
- in_degree vector: vector<int> in_degree(n, 0).
- For each edge (u, v), add v to adj[u], and increment in_degree[v] by 1.

Then, the priority queue (min-heap) is initialized with all nodes with in_degree zero. But since we need to process nodes in order of smallest index first, the priority queue should be a min-heap.

In C++, the priority_queue is a max-heap by default. So to make it a min-heap, we can use a comparator that reverses the order. Or use a std::priority_queue<int, vector<int>, greater<int>>.

Yes, that's the way. So, the priority queue is a min-heap.

Once the queue is built, we process nodes as described.

Now, for the result vector. Let's create a vector<int> result.

Now, during processing, when we pop a node from the queue, we add it to the result. Then, for each neighbor of that node, we decrease their in_degree by 1. If any of those in_degree becomes zero, add to the queue.

At the end, if the size of the result is not equal to n, there's a cycle, so return empty vector.

So, the code structure would be:

#include headers needed: <vector>, <queue>, <algorithm> for priority queue and maybe others.

Wait, the headers needed would be:

- <vector>
- <queue> for priority queue
- <algorithm> for using std::priority_queue with greater<int>?

Wait, the standard headers for priority queue is <queue>, and for the greater comparator, we need to include <functional> perhaps? Or maybe not. Because the priority_queue can take a comparator as template argument.

So, the code would be:

#include <vector>
#include <queue>
#include <functional> // for std::greater?

Wait, the priority_queue is declared as:

std::priority_queue<int, std::vector<int>, std::greater<int>> q;

So, the headers needed are <vector>, <queue>, and <functional> for the comparator.

But maybe <queue> includes <vector>? Not sure. But to be safe, include all needed headers.

Now, the function:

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

    // priority queue
    std::priority_queue<int, std::vector<int>, std::greater<int>> q;

    // initialize queue with nodes with in_degree 0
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
            if (in to_degree[v] == 0) {
                q.push(v);
            }
        }
    }

    if (result.size() != n) {
        return {};
    }

    return result;
}

Wait, but in the code, the loop is for (int v : adj[u])... So, for each neighbor of u, we decrease their in_degree. If after that, their in_degree is zero, add to queue.

Yes.

But what about multiple edges? For example, if there are multiple edges from u to v, then in_degree[v] would be increased by 1 for each edge. So, when processing u, each edge from u to v would decrease in_degree[v] by 1. So, if there are two edges from u to v, then in_degree[v] would be decreased by 2, which is correct.

So, the code should handle that.

Now, testing for cycles. For example, if there is a cycle, then the result size will be less than n, so return empty vector.

But what about if there are multiple components? For example, if the graph is split into two separate parts, then the code would process them in order, but the result would have all nodes. So, the code would return a valid topological order.

Now, the function returns a vector. The order is determined by the priority queue, which picks the smallest index first. So, the code should satisfy the requirement.

So, the code seems correct.

Now, what about the headers? The function uses std::vector, std::priority_queue, and the pair. So, the headers needed are:

- <vector>
- <queue>
- <functional> (for the greater comparator)
- <algorithm> ?

Wait, the code uses std::priority_queue, which is in <queue>. The comparator is std::greater<int>, which is in <functional>.

So, the headers needed are:

#include <vector>
#include <queue>
#include <functional>

But in C++17, those headers are available.

So, the code should be:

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

But in C++17, that's okay.

So, that's the code.

Now, check for possible errors. For example, if n is zero? Well, the function is supposed to handle n=0. But the code would return an empty vector, which is correct.

Another case: if there are no edges, then all nodes are in the queue. The result would be sorted in order of their indices.

Yes.

Another case: if there's a cycle. For example, 2 nodes with edges 0->1 and 1->0. Then in_degree for both is 1. So the queue is empty. The result is empty.

So, the code returns empty vector.

Yes.

So, this should be correct.

Now, the code needs to be enclosed in a single fenced code block, with the headers included.

So, the complete code is:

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

Wait, but the function is supposed to return an empty vector if there's a cycle. So, the code returns that.

Yes.

So, this should be correct.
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