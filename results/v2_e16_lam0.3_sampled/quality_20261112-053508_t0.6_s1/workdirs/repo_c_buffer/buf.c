#include <stdlib.h>
#include <string.h>
#include "buf.h"

void buf_init(Buf *b) { b->data = NULL; b->len = 0; b->cap = 0; }

int buf_append(Buf *b, const char *s, size_t n) {
    if (b->len + n >= b->cap) {  // Changed from '>' to '>=' to prevent overflow
        size_t cap = b->cap ? b->cap * 2 : 16;
        char *p = realloc(b->data, cap);
        if (!p) return -1;
        b->data = p; b->cap = cap;
    }
    memcpy(b->data + b->len, s, n);
    b->len += n;
    return 0;  // Removed the '\0' assignment since it's handled in join()
}

void buf_free(Buf *b) { free(b->data); buf_init(b); }
