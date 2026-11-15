```c
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || *from == '\0') {
        return NULL;
    }

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);

    // First pass: count occurrences and calculate total length
    size_t count = 0;
    size_t total_len = 0;
    const char *p = s;
    while (*p != '\0') {
        if (strncmp(p, from, from_len) == 0) {
            total_len += to_len;
            p += from_len;
            count++;
        } else {
            total_len++;
            p++;
        }
    }

    // Allocate result string
    char *result = (char *)malloc(total_len + 1);
    if (result == NULL) {
        return NULL;
    }

    // Second pass: build the result string
    char *dst = result;
    p = s;
    while (*p != '\0') {
        if (strncmp(p, from, from_len) == 0) {
            memcpy(dst, to, to_len);
            dst += to_len;
            p += from_len;
        } else {
            *dst++ = *p++;
        }
    }
    *dst = '\0';

    return result;
}
```