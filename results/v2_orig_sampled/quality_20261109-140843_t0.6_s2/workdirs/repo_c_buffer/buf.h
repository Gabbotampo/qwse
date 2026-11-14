#ifndef BUF_H
#define BUF_H
#include <stddef.h>
typedef struct { char *data; size_t len, cap; } Buf;
void buf_init(Buf *b);
int buf_append(Buf *b, const char *s, size_t n);
void buf_free(Buf *b);
#endif
