```c
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s || *s == '\0') {
        return -1;
    }

    long value = 0;
    int sign = 1;
    int has_digits = 0;

    // Check for optional sign
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    // Parse digits
    while (*s >= '0' && *s <= '9') {
        value = value * 10 + (*s - '0');
        s++;
        has_digits = 1;
    }

    // Check if at least one digit was parsed
    if (!has_digits) {
        return -1;
    }

    // Apply sign
    value *= sign;

    // Check for overflow
    if (value < LONG_MIN || value > LONG_MAX) {
        return -1;
    }

    *out = value;
    return 0;
}
```