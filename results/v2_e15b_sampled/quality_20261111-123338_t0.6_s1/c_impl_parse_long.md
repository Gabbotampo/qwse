```c
#include <ctype.h>
#include <limits.h>
#include <stdbool.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    bool negative = false;
    if (*s == '-') {
        negative = true;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    while (*s >= '0' && *s <= '9') {
        int digit = *s - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        s++;
    }

    if (*s != '\0') {
        return -1;
    }

    if (negative) {
        value = -value;
    }

    *out = value;
    return 0;
}
```