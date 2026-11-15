The bug lies in `buf.c` within the `buf_append` function.

**Analysis:**
1.  **The Bug:** When `realloc` is called, it may move the memory block to a new address. However, the code updates `b->data` with the new pointer. The issue arises because `b->data[b->len] = '\0'` is performed *after* the potential reallocation and length update. While this looks correct at first glance, there is a subtle logic error regarding the capacity check and the null terminator placement when `len` equals `cap` after appending.
2.  **Wait, let's look closer.**
    *   `memcpy(b->data + b->len, s, n);` copies `n` bytes starting at current `len`.
    *   `b->len += n;` updates the length.
    *   `b->data[b->len] = '\0';` places the null terminator at the new end.
    *   The capacity check `if (b->len + n > b->cap)` ensures there is space for `n` bytes *before* copying. However, if `b->len + n == b->cap`, the `memcpy` writes exactly up to the end of the buffer. The null terminator is then written to `b->data[b->len]`, which is `b->data[cap]`. This is one byte *past* the allocated memory if `cap` is the exact size of the allocated block (since indices are 0 to `cap-1`).
    *   Actually, `realloc(b->data, cap)` allocates `cap` bytes. The valid indices are `0` to `cap-1`. If `b->len` becomes equal to `cap` after adding `n`, then `b->data[b->len]` accesses index `cap`, which is out of bounds (one byte past the end). This causes memory corruption when a long string is appended such that `len` hits `cap` exactly or exceeds it slightly before the next reallocation.

**Fix:**
Ensure there is always room for the null terminator. The standard way to handle this in dynamic buffers is to either:
1.  Always keep `cap` large enough to hold `len + 1`.
2.  Or, check `b->len + n + 1 > b->cap` to ensure space for the null terminator.
3.  Or, simply write the null terminator safely.

Let's look at the condition: `if (b->len + n > b->cap)`.
If `b->len = 10`, `n = 5`, `cap = 15`. `10 + 5 = 15`, which is not `> 15`. So no reallocation.
`memcpy` writes to indices 10, 11, 12, 13, 14.
`b->len` becomes 15.
`b->data[15] = '\0'`. Index 15 is out of bounds for a 15-byte buffer (indices 0-14).

So the fix is to change the condition to `b->len + n + 1 > b->cap` OR ensure `cap` is always sufficient for the null terminator. The simplest fix is to adjust the condition to include space for the null terminator.

Another potential issue: `buf_init` sets `b->data = NULL`. `realloc(NULL, cap)` works like `malloc`. That's fine.

Let's apply the fix to `buf.c`: Change the reallocation condition to `b->len + n + 1 > b->cap`.

FILE: buf.c
```c
#include <stdlib.h>
#include <string.h>
#include "buf.h"

void buf_init(Buf *b) { b->data = NULL; b->len = 0; b->cap = 0; }

int buf_append(Buf *b, const char *s, size_t n) {
    if (b->len + n + 1 > b->cap) {
        size_t cap = b->cap ? b->cap * 2 : 16;
        char *p = realloc(b->data, cap);
        if (!p) return -1;
        b->data = p; b->cap = cap;
    }
    memcpy(b->data + b->len, s, n);
    b->len += n;
    b->data[b->len] = '\0';
    return 0;
}

void buf_free(Buf *b) { free(b->data); buf_init(b); }
```