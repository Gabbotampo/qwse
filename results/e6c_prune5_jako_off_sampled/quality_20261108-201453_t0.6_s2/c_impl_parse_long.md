```c
#include <ctype.h>
#include <stdlib.h>

int parse_long(const char *s, long *out) {
    if (!s || !out || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '-' || *s == '+') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    long value = 0;
    while (*s != '\0') {
        if (!isdigit(*s)) {
            return -1;
        }
        value = value * 10 + (*s - '0');
        s++;
    }

    if (value > LONG_MAX / sign || value < LONG_MIN / sign) {
        return -1;
    }

    *out = value * sign;
    return 0;
}
```