```c
#include <stdio.h>
#include <stdlib.h>
#include <ctype.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        if (*s == '-') {
            sign = -1;
        }
        s++;
    }

    long value = 0;
    while (*s != '\0') {
        if (!isdigit(*s)) {
            return -1;
        }
        int digit = *s - '0';
        if (value > LONG_MAX / 10 || (value == LONG_MAX / 10 && digit > 7)) {
            return -1;
        }
        value = value * 10 + digit;
        s++;
    }

    *out = (long)(sign * value);
    return 0;
}
```