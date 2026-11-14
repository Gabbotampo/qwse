#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "buf.h"
int join(Buf *b, const char **parts, size_t n, const char *sep);
int main(void) {
  Buf b; buf_init(&b);
  const char *p[] = {"alpha", "a-much-longer-second-part-that-overflows-the-doubled-capacity", "c"};
  assert(join(&b, p, 3, ", ") == 0);
  assert(strcmp(b.data, "alpha, a-much-longer-second-part-that-overflows-the-doubled-capacity, c") == 0);
  assert(b.len == strlen(b.data));
  buf_free(&b);
  puts("OK");
  return 0;
}
