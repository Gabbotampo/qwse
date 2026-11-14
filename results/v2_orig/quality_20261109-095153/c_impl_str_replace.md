```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (!from || !*from) return NULL;

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);

    char *result = NULL;
    size_t result_len = 0;
    size_t total_len = 0;

    const char *current = s;
    while (*current) {
        if (strncmp(current, from, from_len) == 0) {
            total_len += to_len;
            current += from_len;
        } else {
            total_len += 1;
            current++;
        }
    }

    result = (char *)malloc(total_len + 1);
    if (!result) return NULL;

    result_len = 0;
    current = s;
    while (*current) {
        if (strncmp(current, from, from_len) == 0) {
            strncpy(result + result_len, to, to_len);
            result_len += to_len;
            current += from_len;
        } else {
            result[result_len++] = *current++;
        }
    }
    result[result_len] = '\0';

    return result;
}
```