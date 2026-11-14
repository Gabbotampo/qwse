```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || to == NULL || *from == '\0') {
        return NULL;
    }

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);

    size_t count = 0;
    const char *p = s;
    while ((p = strchr(p, from[0])) != NULL) {
        if (strncmp(p, from, from_len) == 0) {
            count++;
            p += from_len;
        } else {
            p++;
        }
    }

    size_t new_len = s_len + (to_len - from_len) * count;
    char *result = (char *)malloc(new_len + 1);
    if (result == NULL) {
        return NULL;
    }

    char *q = result;
    p = s;
    while (*p != '\0') {
        if (strncmp(p, from, from_len) == 0) {
            strcpy(q, to);
            q += to_len;
            p += from_len;
        } else {
            *q++ = *p++;
        }
    }
    *q = '\0';
    return result;
}
```