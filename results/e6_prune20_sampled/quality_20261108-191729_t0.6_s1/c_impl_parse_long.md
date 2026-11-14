```c
#include <stdio.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s || *s == '\0') return -1;

    long value = 0;
    int sign = 1;

    if (*s == '-' || *s == '+') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    } else if (*s < '0' || *s > '9') {
        return -1;
    }

    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        value = (long)((value * 10) + (*s - '0'));
        s++;
    }

    if (value > LONG_MAX || value < LONG_MIN) {
        return -1;
    }

    *out = value * sign;
    return 0;
}
```