<think>
Okay, I need to write a C++17 function called topo_sort that takes n and a vector of edges, and returns a topological order. The nodes are numbered from 0 to n-1. The key points are: when there are multiple nodes with in-degree zero, we pick the smallest index first. If there's a cycle, return an empty vector.

So, how to approach this? Well, topological sorting can be done with Kahn's algorithm, which uses a queue. The idea is to process nodes with in-degree zero, and for each, reduce the in-degree of their neighbors. The order in which we process them gives the topological sort.

But since we need to pick the smallest index first when there are multiple options, the queue should be a priority queue (min-heap). Because when we have multiple nodes with in-degree zero, we select the smallest one first. So, using a priority queue (like std::priority_queue) would help here.

Wait, but the standard priority queue in C++ is a max-heap. Oh right, so to make it a min-heap, we can use a comparator that reverses the order. For example, the priority queue can be a std::priority_queue<int, std::vector<int>, std::greater<int>>. That way, the smallest element is popped first.

So the steps are:

1. Build the adjacency list and in-degree array.
   - For each edge u -> v, add v to the adjacency list of u. Also, increment in-degree of v by 1.

2. Initialize a priority queue (min-heap) with all nodes that have in-degree zero.

3. While the queue is not empty:
   - Pop the smallest node u.
   - Add it to the result vector.
   - For each neighbor v of u, decrement their in-degree by 1.
   - If any neighbor's in-degree becomes zero, add it to the queue.

4. If the result vector's size is not equal to n, then there's a cycle. Return empty vector.

So, the function will need to:

- Create an adjacency list (vector of vectors) and an in-degree array (vector of ints).

Let me think about the data structures. The edges are given as a vector of pairs. For each edge (u, v), we add v to the adjacency list of u. So, adjacency is a vector where each element is a list of outgoing edges.

Now, for the in-degree array, we can initialize it as a vector of size n, all zeros. Then for each edge, we increment in_degree[v] by 1.

Once that's set up, the priority queue starts with all nodes with in_degree[i] == 0.

Now, for each node popped from the queue, we process its neighbors.

Now, the result vector is built by appending the popped nodes.

At the end, if the result's size is less than n, there's a cycle. So return empty vector.

So, in code:

The function signature is given. Let's implement it.

Headers needed: <vector>, <queue>, <algorithm> (for std::priority_queue), <stdexcept> maybe? Or just the standard headers.

Wait, the function needs to include headers. So in the code, we need to include the necessary headers. For example, <vector>, <queue>, <algorithm>, <climits> maybe?

Wait, the code will be written as a function. So the code will have to include the headers that are needed.

So the code will start with:

#include <vector>
#include <queue>
#include <algorithm>
#include <functional>

But maybe some others. Let's see.

Now, the function:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {

    // create adjacency list
    std::vector<std::vector<int>> adj(n);
    std::vector<int> in_degree(n, 0);

    for (const auto& edge : edges) {
        int u = edge.first;
        int v = edge.second;
        adj[u].push_back(v);
        in_degree[v]++;
    }

    // priority queue (min-heap)
    std::priority_queue<int, std::vector<int>, std to greater<int>> q;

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
            if (in_degree[v] == 0) {
                q.push(v);
            }
        }
    }

    // check if result has all n nodes
    if (result.size() != n) {
        return {};
    }

    return result;
}

Wait, but the priority queue is a min-heap. So when we push nodes, the smallest is popped first. That's correct.

But wait, the priority queue is a max-heap by default. So using std::greater<int> as the comparator makes it a min-heap. Yes.

So that's correct.

Now, test case: suppose n=3, edges are (0,1), (0,2). Then in_degree for 0 is 0, 1 is 1, 2 is 1. The queue starts with 0. Pop 0, add to result. Then process its neighbors 1 and 2. Their in_degree becomes 0. So the queue now has 1 and 2. Since the priority queue is min-heap, the next popped is 1, then 2. So the result is [0,1,2]. Which is correct.

Another case: if there's a cycle, say n=2, edges (0,1) and (1,0). Then in_degree for 0 and 1 are both 1. So the queue starts empty. The result is empty. So returns empty vector.

Yes.

So that's the code.

Now, the headers needed are:

<vector> for vectors, <queue> for priority queue, <functional> for the comparator (though std::greater is in <algorithm> perhaps? Let me check. The priority queue uses the comparator. The standard headers for std::priority_queue are in <queue>, and the comparator can be std::greater<int>, which is in the std namespace. So including <queue> and <vector> is sufficient. Also, <algorithm> may be needed for some operations, but in this case, the code doesn't use any algorithm functions except for the priority queue.

So the code should include:

#include <vector>
#include <queue>
#include <functional>

Wait, the priority queue uses the comparator. The standard header for priority queue is <queue>, which includes the necessary components. So, the code should include those headers.

So putting it all together, the code would be:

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

Wait, but in C++17, the ternary operator can be used here. So that's okay.

But the code needs to return an empty vector if there's a cycle. So the check is if the result's size is not equal to n, return empty.

Yes.

Now, the code should be correct.

Testing for the case where multiple nodes are available. For example, n=3, edges (0,1), (0,2), (1,2). Then in_degree for 0 is 0, 1 is 1, 2 is 2. The queue starts with 0. Pop 0, add to result. Then process its neighbors 1 and 2. in_degree[1] becomes 0, in_degree[2] becomes 1. So queue now has 1. Pop 1, add to result. Then process neighbor 2. in_degree[2] becomes 0. Add to queue. Pop 2. Result is [0,1,2]. Which is correct.

Another case where nodes are added in order. So the code works.

So this should be the correct implementation.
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