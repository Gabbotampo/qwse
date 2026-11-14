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
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    // Parse digits
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        value = value * 10 + (*s - '0');
        s++;
        has_digits = 1;
    }

    if (!has_digits) {
        return -1;
    }

    // Check for overflow
    if (value > LONG_MAX / sign) {
        return -1;
    }
    if (value < LONG_MIN / sign) {
        return -1;
    }

    *out = (long)(value * sign);
    return 0;
}
```