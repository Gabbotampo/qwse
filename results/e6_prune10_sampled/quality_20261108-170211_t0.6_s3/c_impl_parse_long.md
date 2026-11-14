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
    int i = 0;

    if (s[i] == '-') {
        sign = -1;
        i++;
    } else if (s[i] == '+') {
        i++;
    }

    if (s[i] < '0' || s[i] > '9') {
        return -1;
    }

    while (s[i] >= '0' && s[i] <= '9') {
        value = value * 10 + (s[i] - '0');
        i++;
    }

    if (s[i] != '\0') {
        return -1;
    }

    if (value > LONG_MAX / sign || value < LONG_MIN / sign) {
        return -1;
    }

    *out = (long)(sign * value);
    return 0;
}
```