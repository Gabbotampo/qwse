```c
#include <limits.h>
#include <stddef.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    const char *p = s;
    int negative = 0;

    if (*p == '-') {
        negative = 1;
        p++;
    } else if (*p == '+') {
        p++;
    }

    if (*p == '\0') {
        return -1;
    }

    long result = 0;
    int overflow = 0;

    while (*p != '\0') {
        if (*p < '0' || *p > '9') {
            return -1;
        }

        int digit = *p - '0';

        if (!negative) {
            if (result > (LONG_MAX - digit) / 10) {
                overflow = 1;
                break;
            }
            result = result * 10 + digit;
        } else {
            if (result > (-(long)LONG_MIN - digit) / 10) {
                overflow = 1;
                break;
            }
            result = result * 10 + digit;
        }

        p++;
    }

    if (overflow) {
        return -1;
    }

    if (negative) {
        *out = -result;
    } else {
        *out = result;
    }

    return 0;
}
```