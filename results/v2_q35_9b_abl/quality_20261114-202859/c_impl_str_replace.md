```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || *from == '\0') {
        return NULL;
    }

    size_t len_s = strlen(s);
    size_t len_from = strlen(from);
    size_t len_to = strlen(to);

    if (len_s == 0) {
        return strdup(to);
    }

    // Estimate maximum size: if every char in 's' is replaced, max length is len_s * (len_to + 1) roughly,
    // but simpler: start with len_s + len_to as a safe upper bound if len_from is small.
    // Actually, worst case: "a" replaced by "hello" in "aaaa" -> "hellohellohellohello".
    // So: len_s + (len_to - len_from) * (number of replacements).
    // Simpler approach: start with len_s + len_to, then expand if needed, or just use a dynamic calculation.
    // Let's do a precise calculation:
    // Count non-overlapping occurrences first? Or just build the string and handle overflow.
    // Better: Calculate exact length first.

    size_t count = 0;
    const char *p = s;
    while ((p = strstr(p, from)) != NULL) {
        count++;
        p += len_from; // Move past current 'from' for next search (non-overlapping)
    }

    size_t new_len = len_s + (count * (len_to - len_from));
    char *result = (char *)malloc(new_len + 1);
    if (result == NULL) {
        return NULL;
    }

    size_t idx = 0;
    p = s;
    while (*p != '\0') {
        if (strncmp(p, from, len_from) == 0) {
            // Copy 'to'
            for (size_t i = 0; i < len_to; i++) {
                result[idx++] = to[i];
            }
            p += len_from;
        } else {
            // Copy current char
            result[idx++] = *p;
            p++;
        }
    }
    result[idx] = '\0';

    return result;
}
```