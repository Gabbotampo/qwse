```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || from[0] == '\0') {
        return NULL;
    }

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);

    char *result = (char *)malloc(s_len + 1 + (s_len / from_len) * to_len);
    if (result == NULL) {
        return NULL;
    }

    size_t result_len = 0;
    size_t i = 0;

    while (i < s_len) {
        if (strncmp(s + i, from, from_len) == 0) {
            strcpy(result + result_len, to);
            result_len += to_len;
            i += from_len;
        } else {
            result[result_len++] = s[i++];
        }
    }

    result[result_len] = '\0';
    return result;
}
```