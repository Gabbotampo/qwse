```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    long value = 0;
    int digits = 0;

    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        value = value * 10 + (*s - '0');
        digits++;
        s++;
    }

    if (digits == 0) {
        return -1;
    }

    if (sign == -1 && value > LONG_MAX / 10) {
        return -1;
    }

    if (sign == 1 && value > LONG_MAX) {
        return -1;
    }

    if (sign == -1 && value > LONG_MAX) {
        return -1;
    }

    *out = sign * value;
    return 0;
}
```