```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    long value = 0;
    while (*s >= '0' && *s <= '9') {
        long digit = *s - '0';
        if (value > LONG_MAX / 10 || (value == LONG_MAX / 10 && digit > 7)) {
            return -1;
        }
        value = value * 10 + digit;
        s++;
    }

    if (*s != '\0') {
        return -1;
    }

    *out = value * sign;
    return 0;
}
```