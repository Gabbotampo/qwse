<think>
Okay, I need to write a C++17 function called topo_sort that takes n and a vector of edges, and returns a topological order. The nodes are numbered from 0 to n-1. The key points are: when there are multiple nodes with in-degree zero, pick the smallest index first. If there's a cycle, return an empty vector.

Hmm, topological sort algorithms. The standard approach is Kahn's algorithm, which uses in-degree tracking and a queue. Since we need to pick the smallest index when there are multiple choices, the queue should be a priority queue (min-heap) instead of a regular queue. Because a regular queue would process nodes in the order they were added, but if we have multiple nodes with in-degree zero, we need to select the smallest one each time.

Wait, right. So for Kahn's algorithm, we'll need to:

1. Compute in-degrees for all nodes.
2. Initialize a priority queue (min-heap) with all nodes whose in-degree is zero.
3. While the queue is not empty:
   a. Extract the smallest node (since it's a min-heap).
   b. Add it to the result.
   c. For each neighbor, decrease their in-degree by one. If any of those in-degrees become zero, add them to the queue.
4. If the result's size is not equal to n, there's a cycle, return empty vector.

So first, I need to represent the adjacency list. Let's create a vector of vectors, where adj[u] contains all the nodes that u points to.

Then, for the in-degree array, we can have a vector of integers.

Let me outline the steps:

- Create adjacency list and in-degree array.
- Initialize a priority queue (using std::priority_queue, but since it's a max-heap by default, we need to invert the comparison. Wait, in C++, the priority queue is a max-heap by default. So to get a min-heap, we can use a std::priority_queue with a comparator that reverses the order. For example, using std::greater<int> as the comparator.

Wait, the priority queue's template is std::priority_queue< T, Container, Compare >. So if we use std::greater<int>, then the smallest element is popped first. Wait, no. Wait, the default is std::less, which is a max-heap. So to make a min-heap, we need to use std,greater.

So for the queue, we can use a priority queue with std::greater<int> as the comparator. So the queue will pop the smallest node first.

So, the steps:

Initialize the in-degree array. For each edge (u, v), we add v to adj[u], and increment in-degree[v] by 1.

Then, for all nodes with in-degree zero, push them into the priority queue.

Then, while the queue is not empty:

- Pop the smallest node u.
- Add to result.
- For each neighbor v of u, decrement in-degree[v]. If in-degree[v] becomes zero, push to queue.

If the result's size is not n, then there's a cycle, return empty vector.

Now, the code structure:

The function is std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges).

Headers needed: <vector>, <queue>, <algorithm> (for std::priority_queue), and maybe <climits> for something? Or maybe not.

Wait, the code needs to include the necessary headers. So in the code, we need to include <vector>, <queue>, and maybe <algorithm> for the priority queue.

So, the code will have:

#include <vector>
#include <queue>
#include <algorithm>

But wait, the priority queue is in <queue>, so that's needed.

Now, implementing the function.

Let me think about the variables:

- adj is a vector of vectors. For each node u, adj[u] contains the nodes it points to.

- in_degree is a vector of integers.

Initialize adj as a vector of size n, each element is an empty vector.

Then, for each edge in edges, add the pair to adj. Also, increment in_degree[v] by 1.

Then, create a priority queue (min-heap) of integers. The queue will hold nodes with in_degree zero.

Then, process the queue.

Now, the code:

Inside the function:

std::vector<int> result;

std::priority_queue<int, std::vector<int>, std::greater<int>> q;

Then, for each node from 0 to n-1:

if in_degree[i] == 0, push to q.

Then, while q is not empty:

int u = q.top(); q.pop();

add u to result.

for each neighbor v in adj[u]:

in_degree[v]--;

if in_degree[v] == 0, push to q.

At the end, check if result.size() == n. If yes, return it. Else, return empty vector.

Wait, but what about multiple edges? For example, if there are two edges from u to v, then in_degree[v] would be incremented twice. So the code handles that.

Now, code:

But how to create the adjacency list and in_degree array.

So:

std::vector<std::vector<int>> adj(n);

std::vector<int> in_degree(n, 0);

for (const auto& edge : edges) {

    int u = edge.first;

    int v = edge.second;

    adj[u].push_back(v);

    in_degree[v]++;

}

Then, initialize the queue.

Then, process.

But wait, for the queue, we need to push all nodes with in_degree zero initially.

So:

for (int i = 0; i < n; ++i) {

    if (in_degree[i] == 0) {

        q.push(i);

    }

}

Then, process.

Now, the code.

But wait, the priority queue is a min-heap, so the smallest index is popped first. So that's correct.

Now, what about the case where multiple nodes are available? For example, if nodes 1 and 2 have in_degree zero, the queue will pop 1 first, since it's smaller.

Yes.

Now, the code.

Putting it all together:

The function:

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

    return (result.size() == n) ? result : std::vector<int>();
}

Wait, but in C++17, we can use the ternary operator. So the return is either the result or empty vector.

But what about the case where the result is not of size n? Then there's a cycle.

Yes.

Now, check for the headers. The code includes <vector>, <queue>, and <algorithm>? Well, the algorithm header is not needed here, because the priority queue is in <queue>, and the code uses std::vector and std::pair. So the headers needed are:

<vector>, <queue>, and maybe <utility> for std::pair, but the code uses the pair as given. So the function's parameters are a vector of pairs, so the code will need to include <vector> and <utility> for the pair. But the code may not need to include <utility> if the headers are included via the vector. Wait, the std::pair is part of the standard library, and the headers needed for that are <utility>, but if the code includes <vector>, perhaps it's included via that. Wait, no. The headers for std::pair are in <utility>, so the code must include that.

Wait, in the code, the function's parameter is a vector of pairs. So the code must include <utility> for the pair. But the code as written includes <vector> and <queue>, but not <utility>. So we need to include that.

So the code should include:

#include <vector>
#include <queue>
#include <utility>

But the code may have already included <utility> via other headers. But to be safe, include it.

So the code needs to have these headers.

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

But wait, the function is supposed to return a vector<int>, and in the case of a cycle, return an empty vector.

Yes.

Testing this code: for example, if there's a cycle, like 0 → 1, 1 → 0, then in_degree for 0 and 1 is 1. So the queue starts empty. The result is empty, so returns empty vector.

Another test case: n=3, edges are (0,1), (0,2). Then in_degree is [0, 1, 1]. The queue starts with 0. Pop 0, add to result. Then process its neighbors 1 and 2. Their in_degrees become 0. So they are added to the queue. Now, the queue has 1 and 2. The priority queue will pop 1 first. Then 2. So the result is [0,1,2]. Which is correct.

Another case where nodes are added in order. So the code should work.

So this should be the correct code.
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