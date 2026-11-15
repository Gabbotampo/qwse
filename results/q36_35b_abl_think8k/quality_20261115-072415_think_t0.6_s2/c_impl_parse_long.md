

```c
#include <stddef.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    if (*s == '\0') {
        return -1;
    }

    int negative = 0;
    if (*s == '-') {
        negative = 1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') {
        return -1;
    }

    long result = 0;
    int overflow = 0;

    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }

        int digit = *s - '0';

        if (negative) {
            if (result > (long)(-(LONG_MIN + 1)) / 10 ||
                (result == (long)(-(LONG_MIN + 1)) / 10 && digit > (-(LONG_MIN + 1) % 10))) {
                overflow = 1;
            }
            result = result * 10 - digit;
        } else {
            if (result > (LONG_MAX - digit) / 10) {
                overflow = 1;
            }
            result = result * 10 + digit;
        }

        s++;
    }

    if (overflow) {
        return -1;
    }

    *out = result;
    return 0;
}
```