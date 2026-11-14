```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (!from || !*from) return NULL;

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);
    size_t result_len = 0;

    // Calculate the length of the result string
    for (size_t i = 0; i < s_len;) {
        if (strncmp(s + i, from, from_len) == 0) {
            result_len += to_len;
            i += from_len;
        } else {
            result_len++;
            i++;
        }
    }

    char *result = (char *)malloc(result_len + 1);
    if (!result) return NULL;

    size_t res_idx = 0;
    for (size_t i = 0; i < s_len;) {
        if (strncmp(s + i, from, from_len) == 0) {
            strncpy(result + res_idx, to, to_len);
            res_idx += to_len;
            i += from_len;
        } else {
            result[res_idx++] = s[i];
            i++;
        }
    }
    result[res_idx] = '\0';

    return result;
}
```