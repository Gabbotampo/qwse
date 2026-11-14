```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (!from || strlen(from) == 0) {
        return NULL;
    }

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);

    char *result = (char *)malloc(s_len + 1 + (s_len / from_len) * to_len);
    if (!result) {
        return NULL;
    }

    char *p = result;
    const char *q = s;
    size_t count = 0;

    while (*q) {
        if (strncmp(q, from, from_len) == 0) {
            strcpy(p, to);
            p += to_len;
            q += from_len;
            count++;
        } else {
            *p++ = *q++;
        }
    }

    *p = '\0';
    return result;
}
```