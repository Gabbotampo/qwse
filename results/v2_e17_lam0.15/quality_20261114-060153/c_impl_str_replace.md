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

    char *result = (char *)malloc(s_len + 1 + (s_len / from_len) * to_len);
    if (result == NULL) {
        return NULL;
    }

    char *p = result;
    const char *s_ptr = s;
    const char *from_ptr = from;
    int found = 0;

    while (*s_ptr) {
        if (strncmp(s_ptr, from, from_len) == 0) {
            strcpy(p, to);
            p += to_len;
            s_ptr += from_len;
            found = 1;
        } else {
            *p++ = *s_ptr++;
            found = 0;
        }
    }

    if (!found && *s_ptr == '\0') {
        *p = '\0';
    } else {
        *p = '\0';
        if (found) {
            while (*s_ptr) {
                *p++ = *s_ptr++;
            }
        }
    }

    return result;
}
```