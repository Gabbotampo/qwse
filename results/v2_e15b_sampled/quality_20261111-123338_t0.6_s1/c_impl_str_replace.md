```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (!from || !*from) return NULL;

    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    size_t s_len = strlen(s);

    char *result = malloc(s_len + 1);
    if (!result) return NULL;

    size_t res_pos = 0;
    size_t i = 0;

    while (i < s_len) {
        if (strncmp(&s[i], from, from_len) == 0) {
            strcpy(&result[res_pos], to);
            res_pos += to_len;
            i += from_len;
        } else {
            result[res_pos++] = s[i++];
        }
    }

    result[res_pos] = '\0';
    return result;
}
```