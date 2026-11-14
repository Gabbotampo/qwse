#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) {
        return -1;
    }

    if (*s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    long remainder = LONG_MAX % 10;

    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }

        int digit = c - '0';

        if (value > LONG_MAX / 10) {
            return -1;
        } else if (value == LONG_MAX / 10) {
            if (digit > remainder) {
                return -1;
            }
        }

        value = value * 10 + digit;
        s++;
    }

    *out = sign * value;
    return 0;
}
