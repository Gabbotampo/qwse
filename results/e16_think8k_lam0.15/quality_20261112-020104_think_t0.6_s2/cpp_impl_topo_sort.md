<think>
Okay, I need to write a C++17 function called topo_sort that takes n and a list of edges, and returns a topological order. The nodes are from 0 to n-1. If there's a cycle, return an empty vector. And when there are multiple choices, pick the smallest index first. So the answer is unique.

First, I remember that topological sorting can be done with Kahn's algorithm, which uses in-degree counts and a queue. But since we need to pick the smallest index when there are multiple options, we should use a priority queue (like a min-heap) instead of a regular queue. That way, whenever we have nodes with in-degree zero, we select the smallest one first.

So the steps would be:

1. Build the adjacency list and in-degree array.
2. Initialize a priority queue (min-heap) with all nodes that have in-degree zero.
3. While the queue is not empty:
   a. Pop the smallest node u.
   b. Add u to the result vector.
   c. For each neighbor v of u, decrement their in-degree by 1.
   d. If any neighbor's in-degree becomes zero, add it to the priority queue.
4. If the result vector's size is less than n, there's a cycle, return empty vector. Otherwise, return the result.

Now, let's think about the data structures. The adjacency list can be a vector of vectors. For each node u, adj[u] contains all the nodes v that u points to.

The in-degree array is a vector of integers, initialized to zero. For each edge (u, v), we increment in_degree[v] by 1.

For the priority queue, in C++ we can use std::priority_queue. But since it's a max-heap by default, we need to invert the comparison. So we can use a min-heap by passing a greater<int> comparator.

Wait, right. The priority_queue is by default a max-heap. So to get a min-heap, we need to use std::priority_queue<int, std::vector<int>, std::greater<int>>.

So, initializing the priority queue with all nodes with in-degree zero. Then, each time we pop the smallest node.

Now, let's outline the code:

Include necessary headers: <vector>, <queue>, <algorithm> (for std::swap?), maybe <functional> for the comparator.

Wait, the headers needed are:

- <vector> for std::vector
- <queue> for std::priority_queue
- <algorithm> maybe for something else?

Wait, no. The code will need to include <vector> for the vectors, <queue> for the priority queue, and perhaps <functional> for the comparator. But in C++17, the priority_queue can be constructed with a comparator.

So the function signature is:

std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges);

Inside the function:

Initialize adjacency list as a vector of vectors. adj.resize(n), each element is empty.

Initialize in_degree as a vector of size n, zeros.

Then, for each edge (u, v) in edges:

adj[u].push_back(v);
in_degree[v]++;

Then, create a priority queue. Initialize it with all nodes where in_degree[i] == 0.

But wait, when initializing the priority queue, we need to loop through all nodes from 0 to n-1 and check in_degree[i]. For each such node, push it into the priority queue.

Once that's done, start processing.

Create a result vector.

While the priority queue is not empty:

   Pop the top element (smallest node u).

   Add u to the result.

   For each neighbor v in adj[u]:

      decrement in_degree[v] by 1.

      if in_degree[v] == 0, push v into the priority queue.

After processing, check if the result's size is equal to n. If not, return empty vector. Else, return the result.

Wait, but what about multiple edges? Like, if there are two edges from u to v. Then in_degree[v] would be incremented twice. But that's okay, because when we process u, we'll decrement v's in_degree once for each edge. So that's correct.

Now, code steps.

Implementing this in C++17.

So code:

#include <vector>
#include <queue>
#include <functional> // for std::greater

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
            in_degree[v]--;
            if (in_degree[v] == 0) {
                pq.push(v);
            }
        }
    }
    
    if (result.size() != n) {
        return {};
    }
    return result;
}

Wait, but what about the order of processing? Since the priority queue is a min-heap, each time we pick the smallest available node. So that satisfies the condition of choosing the smallest index first when multiple options are available.

Yes.

Now, check for cycle. If the result has less than n elements, there's a cycle.

So this should work.

Testing with some examples.

For example, if n=3, edges are (0,1), (0,2), (1,2). Then the topological order should be 0,1,2. But according to the code:

Initially, in_degree for 0 is 0, 1 is 1, 2 is 2. So pq starts with 0.

Process 0: add to result. Then, for neighbors 1 and 2. Decrement in_degree[1] to 0, in_degree[2] to 1. So push 1 into pq.

Now pq has 1. Pop 1, add to result. Then process neighbors of 1, which is 2. Decrement in_degree[2] to 0. Push 2. Then pop 2, add to result. Result size is 3, so return [0,1,2].

Another example with cycle: n=2, edges (0,1), (1,0). Then in_degree for 0 and 1 are 1 each. So pq is empty initially. So result is empty, return empty vector.

Yes.

Another case: n=3, edges (0,1), (1,2). Then in_degree for 0 is 0, 1 is 1, 2 is 1. So pq starts with 0. Process 0, then decrement 1's in_degree to 0. Push 1. Then process 1, decrement 2's in_degree to 0. Push 2. Then process 2. Result is [0,1,2].

Another case where multiple nodes are available. Like n=4, edges (0,2), (0,3), (1,2), (1,3). Then initial in_degree: 0:0, 1:0, 2:2, 3:2. So pq starts with 0 and 1. But since it's a min-heap, 0 is popped first. Then after processing 0, in_degree of 2 becomes 1, 3 becomes 1. Then pq has 1. Pop 1, process, decrement 2 and 3 to 0. Then push 2 and 3. Now pq has 2 and 3. Pop 2, then pop 3. So result is [0,1,2,3].

Yes, which is correct.

So the code should handle all cases.

Now, check if all headers are included. The code includes <vector>, <queue>, and <functional> for the greater<int> comparator. Wait, the code uses std::priority_queue with a comparator, which is in <queue> or <functional>?

Actually, the std::priority_queue is declared in <queue>, and the comparator is a template parameter. So the code needs to include <queue> and <vector>. The <functional> is not needed here, because the comparator is std::greater<int>, which is in the std namespace. Wait, but in C++, the std::priority_queue uses the comparator. So the code includes <queue>, which includes the necessary definitions.

Wait, the code uses std::priority_queue<int, std::vector<int>, std::greater<int>>. The std::greater is from the <functional> header. So we need to include <functional> as well.

Wait, yes. Because std::greater is a function object defined in <functional>. So the code should include <functional> to use std::greater<int>.

So in the code, I have:

#include <vector>
#include <queue>
#include <functional>

Yes. So that's correct.

So the code is correct.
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
            in_degree[v]--;
            if (in_degree[v] == 0) {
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