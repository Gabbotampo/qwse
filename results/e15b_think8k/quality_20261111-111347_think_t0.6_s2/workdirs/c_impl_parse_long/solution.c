#include <stdlib.h>
#include <stdio.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    const char *p = s;

    if (*p == '-') {
        sign = -1;
        p++;
    } else if (*p == '+') {
        p++;
    }

    if (*p == '\0') {
        return -1;
    }

    long value = 0;
    while (*p != '\0') {
        if (*p < '0' || *p > '9') {
            return -1;
        }
        int digit = *p - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        p++;
    }

    *out = value * sign;
    return 0;
}
