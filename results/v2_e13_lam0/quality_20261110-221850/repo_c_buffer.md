FILE: buf.c
```c
#include <stdlib.h>
#include <string.h>
#include "buf.h"

void buf_init(Buf *b) { b->data = NULL; b->len = 0; b->cap = 0; }

int buf_append(Buf *b, const char *s, size_t n) {
    if (b->len + n > b->cap) {
        size_t cap = b->cap ? b->cap * 2 : 16;
        char *p = realloc(b->data, cap);
        if (!p) return -1;
        b->data = p; 
        b->cap = cap;
    }
    memcpy(b->data + b->len, s, n);
    b->len += n;
    // The line below was incorrect - it was writing to a single byte
    // instead of the null terminator at the end of the buffer
    b->data[b->len] = '\0';
    return 0;
}

void buf_free(Buf *b) { free(b->data); buf_init(b); }
```