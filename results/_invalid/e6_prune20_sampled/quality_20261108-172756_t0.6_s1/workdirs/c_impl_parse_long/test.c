#include <assert.h>
#include <limits.h>
#include <stdio.h>
int parse_long(const char *s, long *out);
int main(void) {
  long v = 7;
  assert(parse_long("123", &v) == 0 && v == 123);
  assert(parse_long("-45", &v) == 0 && v == -45);
  assert(parse_long("+0", &v) == 0 && v == 0);
  assert(parse_long("9223372036854775807", &v) == 0 && v == LONG_MAX);
  assert(parse_long("-9223372036854775808", &v) == 0 && v == LONG_MIN);
  v = 7;
  assert(parse_long("9223372036854775808", &v) == -1 && v == 7);
  assert(parse_long("-9223372036854775809", &v) == -1 && v == 7);
  assert(parse_long("", &v) == -1 && v == 7);
  assert(parse_long("-", &v) == -1 && v == 7);
  assert(parse_long(" 1", &v) == -1 && v == 7);
  assert(parse_long("12a", &v) == -1 && v == 7);
  assert(parse_long(NULL, &v) == -1 && v == 7);
  puts("OK");
  return 0;
}
