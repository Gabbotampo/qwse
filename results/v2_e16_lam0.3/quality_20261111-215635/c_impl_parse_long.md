```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int parse_long(const char *s, long *out) {
    if (!s || *s == '\0') {
        return -1;
    }

    int sign = 1;
    const char *p = s;

    if (*p == '+' || *p == '-') {
        sign = (*p == '-' ? -1 : 1);
        p++;
    }

    if (*p == '\0') {
        return -1;
    }

    long value = 0;
    while (*p >= '0' && *p <= '9') {
        if (value > LONG_MAX / 10 || (value == LONG_MAX / 10 && (*p - '0') > 7)) {
            return -1;
        }
        value = value * 10 + (*p - '0');
        p++;
    }

    if (*p != '\0') {
        return -1;
    }

    *out = sign * value;
    return 0;
}
```