```c
#include <limits.h>
#include <stddef.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    const char *p = s;
    int sign = 1;

    if (*p == '+') {
        p++;
    } else if (*p == '-') {
        sign = -1;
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

        if (sign == 1) {
            if (result > LONG_MAX / 10 || (result == LONG_MAX / 10 && digit > LONG_MAX % 10)) {
                overflow = 1;
                break;
            }
            result = result * 10 + digit;
        } else {
            if (result > -(LONG_MIN / 10) || (result == -(LONG_MIN / 10) && digit > -(LONG_MIN % 10))) {
                overflow = 1;
                break;
            }
            result = result * 10 - digit;
        }

        p++;
    }

    if (overflow) {
        return -1;
    }

    *out = result;
    return 0;
}
```