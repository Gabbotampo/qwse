```c
#include <stdio.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    long value = 0;
    int sign = 1;

    if (*s == '-' || *s == '+') {
        if (*s == '-') sign = -1;
        else if (*s == '+') sign = 1;
        else return -1;
        s++;
    }

    if (*s == '\0') return -1;

    for (; *s >= '0' && *s <= '9'; s++) {
        value = (value * 10) + (*s - '0');
        if (value > LONG_MAX) return -1;
    }

    if (*s != '\0') return -1;

    *out = sign * value;
    return 0;
}
```