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
        b->data = p; b->cap = cap;
    }
    memcpy(b->data + b->len, s, n);
    b->len += n;
    // Do not add a null terminator here, as it's not needed for the join function
    // and can cause issues with long strings
    return 0;
}

void buf_free(Buf *b) { free(b->data); buf_init(b); }
```

FILE: join.c
```c
#include <string.h>
#include "buf.h"

/* Join the strings with sep into b (b must be initialised). */
int join(Buf *b, const char **parts, size_t n, const char *sep) {
    for (size_t i = 0; i < n; i++) {
        if (i && buf_append(b, sep, strlen(sep))) return -1;
        if (buf_append(b, parts[i], strlen(parts[i]))) return -1;
    }
    // Add null terminator at the end of the buffer
    if (b->len < b->cap) {
        b->data[b->len] = '\0';
    }
    return 0;
}
```