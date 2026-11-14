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
    if (*s == '-' || *s == '+') {
        if (*s == '-') sign = -1;
        s++;
    }

    // Parse digits
    while (*s >= '0' && *s <= '9') {
        value = value * 10 + (*s - '0');
        s++;
        has_digits = 1;
    }

    // Check if there are any digits
    if (!has_digits) {
        return -1;
    }

    // Check for overflow
    if (value > LONG_MAX / sign) {
        return -1;
    }

    value *= sign;

    // Check if the entire string was consumed
    if (*s != '\0') {
        return -1;
    }

    *out = value;
    return 0;
}
```