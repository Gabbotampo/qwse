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

    char *result = NULL;
    size_t result_len = 0;
    size_t total_len = 0;
    const char *p = s;
    const char *q = s;

    while ((q = strstr(p, from))) {
        total_len += (q - p) + to_len;
        p = q + from_len;
    }
    total_len += strlen(p);

    result = (char *)malloc(total_len + 1);
    if (!result) {
        return NULL;
    }

    char *r = result;
    while ((q = strstr(p, from))) {
        size_t diff = q - p;
        memcpy(r, p, diff);
        r += diff;
        memcpy(r, to, to_len);
        r += to_len;
        p = q + from_len;
    }
    memcpy(r, p, strlen(p));
    r += strlen(p);
    *r = '\0';

    return result;
}
```