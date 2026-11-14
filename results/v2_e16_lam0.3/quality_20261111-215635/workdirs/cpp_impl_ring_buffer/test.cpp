#include <cassert>
#include <iostream>
#include <string>
#include "ring.hpp"
int main() { RingBuffer<std::string> r(2); assert(r.push("a") && r.push("b") && !r.push("c") && r.full());
  assert(*r.pop() == "a"); assert(r.push("c")); assert(*r.pop() == "b" && *r.pop() == "c");
  assert(!r.pop() && r.size() == 0); for (int i = 0; i < 10; i++) { assert(r.push(std::to_string(i))); assert(*r.pop() == std::to_string(i)); }
  std::cout << "OK\n"; }
