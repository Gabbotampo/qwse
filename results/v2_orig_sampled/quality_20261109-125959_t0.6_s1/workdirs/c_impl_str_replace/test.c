#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *str_replace(const char *s, const char *from, const char *to);
static void ck(const char *s, const char *f, const char *t, const char *w) { char *r = str_replace(s, f, t);
  if (strcmp(r, w)) { printf("got %s want %s\n", r, w); exit(1); } free(r); }
int main(void) { ck("a-b-c", "-", "--", "a--b--c"); ck("aaa", "aa", "b", "ba");
  ck("hello", "x", "y", "hello"); ck("", "a", "b", ""); ck("abcabc", "abc", "", "");
  assert(str_replace("x", "", "y") == NULL); puts("OK"); return 0; }
