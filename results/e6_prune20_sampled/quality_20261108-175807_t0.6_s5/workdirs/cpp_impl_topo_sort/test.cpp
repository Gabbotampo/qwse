#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges);
int main() {
  assert((topo_sort(4, {{3, 1}, {1, 0}, {2, 0}}) == std::vector<int>{2, 3, 1, 0}));
  assert((topo_sort(3, {}) == std::vector<int>{0, 1, 2}));
  assert(topo_sort(3, {{0, 1}, {1, 2}, {2, 0}}).empty());
  assert((topo_sort(1, {}) == std::vector<int>{0}));
  assert((topo_sort(5, {{4, 0}, {4, 1}, {0, 2}, {1, 2}, {3, 2}}) == std::vector<int>{3, 4, 0, 1, 2}));
  std::cout << "OK\n";
}
