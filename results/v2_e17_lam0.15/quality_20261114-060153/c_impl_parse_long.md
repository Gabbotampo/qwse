```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    long value = 0;
    int digits_read = 0;

    while (*s >= '0' && *s <= '9') {
        value = value * 10 + (*s - '0');
        digits_read++;
        s++;
    }

    if (digits_read == 0) {
        return -1;
    }

    if (value > LONG_MAX / sign || (value == LONG_MAX / sign && sign == 1 && *s != '\0')) {
        return -1;
    }

    if (value < LONG_MIN / sign || (value == LONG_MIN / sign && sign == -1 && *s != '\0')) {
        return -1;
    }

    *out = value * sign;
    return 0;
}
```