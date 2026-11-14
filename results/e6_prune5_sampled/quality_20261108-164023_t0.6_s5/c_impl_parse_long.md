```c
#include <ctype.h>
#include <limits.h>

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

    if (value > LONG_MAX / sign || (sign == -1 && value > LONG_MAX)) {
        return -1;
    }

    *out = (long)(sign * value);
    return 0;
}
```