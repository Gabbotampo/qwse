```c
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || *from == '\0') {
        return NULL;
    }
    if (s == NULL) {
        s = "";
    }
    if (to == NULL) {
        to = "";
    }

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);

    /* First pass: calculate the length of the resulting string */
    size_t result_len = 0;
    const char *p = s;
    while (*p != '\0') {
        if (strncmp(p, from, from_len) == 0) {
            result_len += to_len;
            p += from_len;
        } else {
            result_len++;
            p++;
        }
    }

    /* Allocate memory for the result string (+1 for null terminator) */
    char *result = (char *)malloc(result_len + 1);
    if (result == NULL) {
        return NULL;
    }

    /* Second pass: build the result string */
    char *r = result;
    p = s;
    while (*p != '\0') {
        if (strncmp(p, from, from_len) == 0) {
            memcpy(r, to, to_len);
            r += to_len;
            p += from_len;
        } else {
            *r = *p;
            r++;
            p++;
        }
    }
    *r = '\0';

    return result;
}
```