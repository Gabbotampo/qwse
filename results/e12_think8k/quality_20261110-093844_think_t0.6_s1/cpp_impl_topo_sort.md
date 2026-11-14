<think>
Okay, I need to write a C++17 function for topological sorting. The function is called topo_sort and takes n and a vector of edges. The nodes are 0 to n-1. The output should be a topological order, and when there's a choice, pick the smallest index first. If there's a cycle, return an empty vector.

First, I remember that topological sort can be done using Kahn's algorithm, which uses in-degree counts and a queue. The key here is to always pick the node with the smallest index when there are multiple choices. So, instead of a regular queue, maybe a priority queue (min-heap) would work. Because when you have nodes with in-degree zero, you select the smallest one first.

So the steps would be:

1. Build the adjacency list and in-degree array.
2. Initialize a priority queue (min-heap) with all nodes that have in-degree zero.
3. While the queue is not empty:
   a. Extract the smallest node u.
   b. Add u to the result vector.
   c. For each neighbor v of u, decrease their in-degree by 1.
   d. If any neighbor's in-degree becomes zero, add it to the queue.
4. If the result vector's size is not n, then there's a cycle, return empty vector.

Now, for the data structures:

- Adjacency list: a vector of vectors. For each node, list its outgoing edges.
- In-degree: a vector of integers, initialized to zero. For each edge u->v, increment in_degree[v] by 1.

Implementing the priority queue: in C++, the standard library has a priority_queue, which by default is a max-heap. To make it a min-heap, we can use a comparator that reverses the order. So, the priority queue should be a min-heap, so when we push nodes, the smallest is extracted first.

So, the priority queue will be a std::priority_queue<int, std::vector<int>, std::greater<int>>.

Now, for the function:

- Parameters: n is the number of nodes, edges is the list of directed edges.
- Return type is std::vector<int>.

Now, code outline:

- Create adjacency list: vector<vector<int>> adj(n).
- Create in_degree vector: vector<int> in_degree(n, 0).
- For each edge (u, v) in edges:
   - adj[u].push_back(v)
   - in_degree[v]++

Then, initialize the priority queue with all nodes where in_degree is zero.

Then, process the queue:

std::vector<int> result;
std::priority_queue<int, std::vector<int>, std::greater<int>> q;

for (int i = 0; i < n; ++i) {
    if (in_degree[i] == 0) {
        q.push(i);
    }
}

while (!q.empty()) {
    int u = q.top();
    q.pop();
    result.push_back(u);
    for (int v : adj[u]) {
        in_degree[v]--;
        if (in
    }
}

After processing, if result.size() != n, return empty vector.

Wait, code for the loop:

Inside the while loop:

for (int v : adj[u]) {
    in_degree[v]--;
    if (in_degree[v] == 0) {
        q.push(v);
    }
}

Yes.

So, after processing all nodes, check if result.size() == n. If yes, return it. Else, return empty vector.

Now, handle the headers. The function needs to include headers for vectors, pairs, and priority_queue.

So, the headers needed are:

#include <vector>
#include <queue>
#include <algorithm> // for std::swap or others?

Probably, the headers needed are:

#include <vector>
#include <queue>
#include <utility> // for std::pair

But the function is using std::vector, std::priority_queue, etc.

Now, the code:

Implementing the function:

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

    if (result.size() == n) {
        return result;
    } else {
        return {};
    }
}

Wait, but what about multiple edges? Like, if there are multiple edges from u to v, the in_degree for v is incremented multiple times. That's correct, since each edge contributes to the in-degree.

Testing for a cycle: if after processing all possible nodes, the result has less than n elements, then there's a cycle.

This should handle all cases.

Now, include the necessary headers. The function uses std::vector, std::priority_queue, and std::pair. So the headers needed are:

#include <vector>
#include <queue>
#include <utility>

But the function is part of a code block. So the code should include these headers.

Now, putting it all together.

The code should be in a single fenced code block, with the function definition.

So the complete code would be:

#include <vector>
#include <queue>
#include <utility>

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

Wait, the return statement can be written as:

return (result.size() == n) ? result : std::vector<int>{};

Which is equivalent to checking if the size is n, return the result, else return empty vector.

Yes.

Now, check for possible errors.

What if n is zero? Well, the problem says nodes are 0..n-1, so n is at least 1? Well, the function can handle n=0, but the problem probably expects n >= 1. But the code should handle it.

Another case: if there are multiple nodes with in_degree zero, the priority queue ensures that the smallest is selected first.

Yes, because the priority queue is a min-heap, so the smallest index is popped first.

So, this should satisfy the requirement of choosing the smallest index when multiple options are available.

Thus, the code should be correct.
</think>

```cpp
#include <vector>
#include <queue>
#include <utility>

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