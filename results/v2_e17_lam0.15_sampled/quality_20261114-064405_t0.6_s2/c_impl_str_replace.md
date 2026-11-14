```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || *from == '\0') {
        return NULL;
    }

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);

    char *result = malloc(s_len + (to_len - from_len) * (s_len / from_len + 1) + 1);
    if (result == NULL) {
        return NULL;
    }

    char *p = result;
    const char *s_ptr = s;
    const char *from_ptr = from;

    while (*s_ptr) {
        if (strncmp(s_ptr, from, from_len) == 0) {
            strcpy(p, to);
            p += to_len;
            s_ptr += from_len;
        } else {
            *p++ = *s_ptr++;
        }
    }

    *p = '\0';
    return result;
}
```