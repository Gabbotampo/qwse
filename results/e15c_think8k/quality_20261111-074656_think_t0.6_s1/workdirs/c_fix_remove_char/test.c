#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *remove_char(const char *s, char ch);
static void check(const char *in, char ch, const char *want) {
  char *got = remove_char(in, ch);
  assert(got != NULL);
  if (strcmp(got, want) != 0) { printf("got '%s' want '%s'\n", got, want); exit(1); }
  free(got);
}
int main(void) {
  check("hello", 'l', "heo");
  check("abc", 'x', "abc");
  check("", 'a', "");
  check("aaaa", 'a', "");
  puts("OK");
  return 0;
}
