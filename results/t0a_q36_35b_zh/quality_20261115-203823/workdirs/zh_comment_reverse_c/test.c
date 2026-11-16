#include <assert.h>
#include <stddef.h>
void reverse_ints(int *a, size_t n);
int main(void) {
  int a[] = {1, 2, 3, 4, 5};
  reverse_ints(a, 5);
  assert(a[0] == 5 && a[1] == 4 && a[2] == 3 && a[3] == 2 && a[4] == 1);
  int b[] = {7, 8};
  reverse_ints(b, 2);
  assert(b[0] == 8 && b[1] == 7);
  int c[] = {9};
  reverse_ints(c, 1);
  assert(c[0] == 9);
  int d[1] = {3};
  reverse_ints(d, 0);
  assert(d[0] == 3);
  return 0;
}
