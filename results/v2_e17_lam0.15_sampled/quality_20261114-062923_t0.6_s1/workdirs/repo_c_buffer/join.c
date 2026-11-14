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
