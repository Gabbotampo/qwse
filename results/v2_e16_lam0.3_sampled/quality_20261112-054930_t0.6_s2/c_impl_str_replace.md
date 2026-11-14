```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (!from || strlen(from) == 0) {
        return NULL;
    }

    size_t s_len = strlen(s);
    size_t from_len = strlen(from);
    size_t to_len = strlen(to);

    char *result = (char *)malloc(s_len + (to_len - from_len) * (s_len / from_len + 1));
    if (!result) {
        return NULL;
    }

    size_t i = 0, j = 0;
    while (i < s_len) {
        if (strncmp(s + i, from, from_len) == 0) {
            strcpy(result + j, to);
            j += to_len;
            i += from_len;
        } else {
            result[j++] = s[i++];
        }
    }
    result[j] = '\0';

    return result;
}
```