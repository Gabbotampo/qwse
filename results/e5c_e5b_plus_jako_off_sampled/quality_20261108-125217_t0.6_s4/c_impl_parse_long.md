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
    int is_started = 0;

    if (*s == '-' || *s == '+') {
        sign = (*s == '-') ? -1 : 1;
        s++;
        is_started = 1;
    }

    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        value = value * 10 + (*s - '0');
        s++;
        is_started = 1;
    }

    if (!is_started) {
        return -1;
    }

    if (value > LONG_MAX / (sign == -1 ? 1 : 1) || value < LONG_MIN / (sign == -1 ? 1 : 1)) {
        return -1;
    }

    *out = (long)(sign * value);
    return 0;
}
```