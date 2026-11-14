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
    size_t total_len = s_len;

    // Count the number of replacements
    size_t replace_count = 0;
    for (size_t i = 0; i <= s_len - from_len; ++i) {
        if (strncmp(s + i, from, from_len) == 0) {
            replace_count++;
            i += from_len - 1; // Skip over the matched characters
        }
    }

    // Calculate the new length
    total_len += replace_count * (to_len - from_len);

    char *result = (char *)malloc(total_len + 1);
    if (!result) {
        return NULL;
    }

    size_t result_pos = 0;
    size_t s_pos = 0;

    while (s_pos <= s_len) {
        if (s_pos + from_len <= s_len && strncmp(s + s_pos, from, from_len) == 0) {
            // Replace
            memcpy(result + result_pos, to, to_len);
            result_pos += to_len;
            s_pos += from_len;
        } else {
            // Copy character
            result[result_pos++] = s[s_pos++];
        }
    }

    result[result_pos] = '\0';
    return result;
}
```