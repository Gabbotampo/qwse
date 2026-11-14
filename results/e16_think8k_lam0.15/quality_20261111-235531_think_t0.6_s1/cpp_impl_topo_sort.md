<think>
Okay, I need to write a C++17 function called topo_sort that takes the number of nodes n and a vector of edges, then returns a topological order. If there's a cycle, return an empty vector. The nodes are 0 to n-1, and when multiple nodes are available, pick the smallest index first. So the answer is unique.

First, I remember that topological sorting can be done using Kahn's algorithm, which uses in-degree counts and a queue. Since we need to pick the smallest index when there are multiple choices, the queue should be a priority queue (min-heap) instead of a regular queue.

So the steps would be:

1. Build the adjacency list for the graph.
2. Calculate the in-degree for each node.
3. Use a priority queue (min-heap) to select the node with the smallest index and in-degree zero.
4. Process each node by removing it from the queue, adding it to the result, and then reducing the in-degree of its neighbors. If any neighbor's in-degree becomes zero, add it to the queue.
5. If the result's size is less than n, there's a cycle, return empty vector.

Let me think about the data structures. The adjacency list can be a vector of vectors. For each node u, adj[u] contains all the nodes v that u points to.

For in-degrees, a vector of integers where in_degree[i] is the current in-degree of node i.

Now, the priority queue. In C++, the standard priority queue is a max-heap by default. To make it a min-heap, I can use a vector and push elements, but when I push, I can invert the values. Wait, no, the priority queue can be a min-heap by using a comparator. Wait, in C++17, the priority_queue can be constructed with a comparator. So for example, using std::priority_queue<int, std::vector<int>, std::greater<int>> which makes it a min-heap.

So, initially, we push all nodes with in_degree zero into the priority queue.

Let me outline the code:

- Include necessary headers: <vector>, <queue>, <algorithm>, <stack> maybe? Wait, for the priority queue, need <queue>, and for vectors, <vector>, and maybe <utility> for the pair. Also, need to include <algorithm> for any functions like std::make_heap or others? Probably not, since we're using the standard priority queue.

So the headers would be:

#include <vector>
#include <queue>
#include <utility>

Wait, the edges are given as std::vector<std::pair<int, int>>, so we need <utility> for pair. So include that.

Now, the function:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {

First, build adjacency list and in_degree array.

Initialize adj as a vector of vectors. adj.resize(n), each element is an empty vector.

Then, for each edge (u, v), add v to adj[u], and increment in_degree[v] by 1.

Once the adjacency list and in_degree are built, create a priority queue (min-heap) for nodes with in_degree zero.

Initialize the queue with all nodes i where in_degree[i] == 0.

Then, process the queue:

std::vector<int> result;

while (!pq.empty()) {
    int u = pq.top();
    pq.pop();
    result.push_back(u);
    for (int v : adj[u]) {
        in_degree[v]--;
        if (in_degree[v] == 0) {
            pq.push(v);
        }
    }
}

After processing, if result.size() != n, return empty vector.

Else return result.

Wait, but in C++, the priority queue is a max-heap by default. So to make it a min-heap, we need to use std::priority_queue<int, std::vector<int>, std::greater<int>>.

So in the code:

std::priority_queue<int, std::vector<int>, std::greater<int>> pq;

Then, for each node with in_degree zero, push into pq.

But wait, what about nodes that are not in the queue? Like, if a node's in_degree becomes zero after some processing, we add it to the queue.

Now, let's think about the example. Suppose n=3, edges are (0,1), (0,2), (1,2). Then in_degree for 0 is 0, 1 is 1, 2 is 2. Initially, pq has 0. Pop 0, add to result. Then process its neighbors 1 and 2. Decrement in_degree of 1 to 0, and 2 to 1. So push 1 into pq. Now pq has 1. Pop 1, add to result. Process its neighbor 2, decrement in_degree to 0. Push 2. Pop 2, add to result. So result is [0,1,2], which is correct.

Another example with cycle: n=2, edges (0,1), (1,0). Then in_degree for 0 is 1, 1 is 1. Initially, pq is empty. So result is empty.

Now, code steps:

Initialize adj and in_degree.

adj.resize(n), and for each edge (u, v), adj[u].push_back(v), and in_degree[v]++.

Then, create the priority queue. Iterate from 0 to n-1, check if in_degree[i] is zero. Push those into pq.

Then process as above.

Now, code:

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
    
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            pq.push(i);
        }
    }
    
    std::vector<int> result;
    while (!pq.empty()) {
        int u = pq.top();
        pq.pop();
        result.push_back(u);
        for (int v : adj[u]) {
            if (--in_degree[v] == 0) {
                pq.push(v);
            }
        }
    }
    
    if (result.size() != n) {
        return {};
    }
    return result;
}

Wait, but when we decrement in_degree[v], we check if it becomes zero. So in the code, after decrementing, if it's zero, push to pq.

But in the code above, it's written as:

if (--in_degree[v] == 0) { ... }

Yes, that's correct.

But wait, what if multiple edges from u to v? Like two edges from u to v. Then in_degree[v] would be increased by two. Then when u is processed, in_degree[v] is decremented twice. But that's correct because each edge contributes to in_degree.

So the code should handle that.

Testing for cycle: if after processing, the result has less than n elements, return empty.

Yes.

Now, check the headers: we need <vector>, <queue>, and <utility> for the pair. So the code includes those.

So the code should be correct.

Let me check for possible errors.

What if n is zero? Well, the problem says nodes are 0..n-1, so if n is zero, the code would have adj.resize(0), and the loop for edges would process them. But the result would be empty, and since result.size() is zero, which equals n (zero), so returns empty vector. Which is correct.

Another case: n=1, no edges. Then in_degree[0] is zero, pushed into pq. Processed, result size is 1, returns [0].

Yes.

So the code should be correct.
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
    
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    for (int i = 0; i < n; ++i) {
        if (in_degree[i] == 0) {
            pq.push(i);
        }
    }
    
    std::vector<int> result;
    while (!pq.empty()) {
        int u = pq.top();
        pq.pop();
        result.push_back(u);
        for (int v : adj[u]) {
            if (--in_degree[v] == 0) {
                pq.push(v);
            }
        }
    }
    
    if (result.size() != n) {
        return {};
    }
    return result;
}
```