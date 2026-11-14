```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (!from || !*from) {
        return NULL;
    }

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);

    char *result = (char *)malloc(s_len + 1 + (s_len / from_len) * to_len);
    if (!result) {
        return NULL;
    }

    char *result_ptr = result;
    const char *s_ptr = s;
    const char *s_end = s + s_len;

    while (s_ptr < s_end) {
        const char *match_start = s_ptr;
        int match = 1;
        for (size_t i = 0; i < from_len; ++i) {
            if (s_ptr[i] != from[i]) {
                match = 0;
                break;
            }
        }
        if (match) {
            memcpy(result_ptr, to, to_len);
            result_ptr += to_len;
            s_ptr += from_len;
        } else {
            *result_ptr++ = *s_ptr++;
        }
    }

    *result_ptr = '\0';
    return result;
}
```