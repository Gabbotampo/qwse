```c
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    long result = 0;
    int sign = 1;
    int i = 0;

    // Handle optional sign
    if (*s == '-') {
        sign = -1;
        i++;
    } else if (*s == '+') {
        i++;
    }

    // Parse digits
    if (i >= strlen(s)) {
        return -1;
    }

    for (; i < strlen(s); i++) {
        char c = s[i];
        if (c < '0' || c > '9') {
            return -1;
        }
        result = result * 10 + (c - '0');
    }

    // Check if the entire string was consumed
    if (i != strlen(s)) {
        return -1;
    }

    // Check for integer overflow
    if ((sign == -1 && result > LONG_MAX) || (sign == 1 && result > LONG_MAX)) {
        return -1;
    }

    *out = sign * result;
    return 0;
}
```