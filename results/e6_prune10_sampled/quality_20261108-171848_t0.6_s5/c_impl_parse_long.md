```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int parse_long(const char *s, long *out) {
    if (!s || !out || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '-' || *s == '+') {
        if (*s == '-') sign = -1;
        s++;
    }

    long value = 0;
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        value = value * 10 + (*s - '0');
        s++;
    }

    if (value > LONG_MAX / 10 || (value == LONG_MAX / 10 && (*s - '0') > 7)) {
        return -1;
    }
    if (value < LONG_MIN / 10 || (value == LONG_MIN / 10 && (*s - '0') > 7)) {
        return -
```