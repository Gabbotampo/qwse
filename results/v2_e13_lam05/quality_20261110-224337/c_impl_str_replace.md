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

    size_t result_len = s_len;
    size_t count = 0;
    const char *pos = s;

    // Count occurrences of 'from'
    while ((pos = strstr(pos, from)) != NULL) {
        count++;
        pos += from_len;
    }

    // Calculate new length
    result_len += (to_len - from_len) * count;

    char *result = (char *)malloc(result_len + 1);
    if (!result) {
        return NULL;
    }

    char *dest = result;
    pos = s;

    while ((pos = strstr(pos, from)) != NULL) {
        // Copy characters before 'from'
        size_t diff = pos - s;
        memcpy(dest, s, diff);
        dest += diff;
        s = pos;

        // Copy 'to'
        memcpy(dest, to, to_len);
        dest += to_len;

        // Move past 'from'
        pos += from_len;
    }

    // Copy remaining characters
    memcpy(dest, s, strlen(s));
    dest += strlen(s);
    *dest = '\0';

    return result;
}
```