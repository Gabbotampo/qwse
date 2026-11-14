```c
#include <ctype.h>
#include <stdlib.h>

int parse_long(const char *s, long *out) {
    if (!s || !out || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        ++s;
    }

    long value = 0;
    while (*s >= '0' && *s <= '9') {
        value = value * 10 + (*s - '0');
        ++s;
    }

    if (*s != '\0') {
        return -1;
    }

    if (value > LONG_MAX / sign || value < LONG_MIN / sign) {
        return -1;
    }

    *out = (long)(value * sign);
    return 0;
}
```