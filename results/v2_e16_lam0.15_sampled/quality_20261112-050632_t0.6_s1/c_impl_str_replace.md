```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || strlen(from) == 0) {
        return NULL;
    }

    size_t s_len = strlen(s);
    size_t from_len = strlen(from);
    size_t to_len = strlen(to);

    size_t count = 0;
    const char *pos = s;
    while ((pos = strstr(pos, from)) != NULL) {
        count++;
        pos += from_len;
    }

    size_t new_len = s_len + (to_len - from_len) * count;
    char *result = (char *)malloc(new_len + 1);
    if (result == NULL) {
        return NULL;
    }

    char *dest = result;
    pos = s;
    while ((pos = strstr(pos, from)) != NULL) {
        strncpy(dest, s, pos - s);
        dest += pos - s;
        strcpy(dest, to);
        dest += to_len;
        pos += from_len;
        s = pos;
    }
    strcpy(dest, s);

    return result;
}
```