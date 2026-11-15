#include <cassert>
#include <iostream>
#include <vector>
void remove_evens(std::vector<int>& v);
int main() {
  std::vector<int> a{2, 4, 6, 1, 3, 8, 5, 10};
  remove_evens(a);
  assert((a == std::vector<int>{1, 3, 5}));
  std::vector<int> b{-2, -3, 0, 7};
  remove_evens(b);
  assert((b == std::vector<int>{-3, 7}));
  std::vector<int> c;
  remove_evens(c);
  assert(c.empty());
  std::cout << "OK\n";
}
