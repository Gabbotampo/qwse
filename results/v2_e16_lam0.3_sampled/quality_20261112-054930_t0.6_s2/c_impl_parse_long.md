```c
#include <stdio.h>
#include <ctype.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s || !out || *s == '\0') {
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
    while (*p != '\0') {
        if (!isdigit((unsigned char)*p)) {
            return -1;
        }
        int digit = *p - '0';
        if (value > LONG_MAX / 10 || (value == LONG_MAX / 10 && digit > 7)) {
            return -1;
        }
        value = value * 10 + digit;
        p++;
    }

    *out = sign * value;
    return 0;
}
```