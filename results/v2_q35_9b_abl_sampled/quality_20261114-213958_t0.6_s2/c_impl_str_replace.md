```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || *from == '\0') {
        return NULL;
    }

    const char *p = s;
    size_t len_from = strlen(from);
    size_t len_to = strlen(to);

    if (len_from == 0) {
        return NULL;
    }

    // Allocate worst-case buffer: original length if 'to' is longer than 'from'
    // Actually, let's start with a safe estimate or dynamic growth.
    // Simple approach: scan and count, then malloc.
    const char *search_ptr = s;
    size_t count = 0;

    // First pass to determine size
    while ((search_ptr = strstr(search_ptr, from)) != NULL) {
        count++;
        search_ptr += len_from;
    }

    if (count == 0) {
        return (char *)malloc(strlen(s) + 1);
    }

    size_t new_len = strlen(s) + (count * (len_to - len_from));
    char *result = (char *)malloc(new_len + 1);
    if (result == NULL) {
        return NULL;
    }

    size_t result_idx = 0;
    search_ptr = s;

    while ((search_ptr = strstr(search_ptr, from)) != NULL) {
        // Copy segment before the match
        size_t segment_len = search_ptr - s; // Wait, s is fixed, we need relative or use a pointer
        // Let's use a pointer `current` relative to `s` logic or just track index.
        // Actually, simpler: copy from `s` up to `search_ptr`.
        // But `search_ptr` moves. Let's use a `current` pointer for the source.
    }

    // Refined single pass logic
    const char *current = s;
    while ((search_ptr = strstr(current, from)) != NULL) {
        // Copy the part before the match
        size_t len = search_ptr - current;
        if (len > 0) {
            memcpy(result + result_idx, current, len);
            result_idx += len;
        }

        // Copy the replacement
        memcpy(result + result_idx, to, len_to);
        result_idx += len_to;

        // Move current past the matched 'from'
        current = search_ptr + len_from;
    }

    // Copy the tail
    size_t tail_len = strlen(current);
    if (tail_len > 0) {
        memcpy(result + result_idx, current, tail_len);
        result_idx += tail_len;
    }

    result[result_idx] = '\0';
    return result;
}
```