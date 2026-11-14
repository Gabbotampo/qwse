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

    long val = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        val = val * 10 + digit;
        s++;
    }

    val *= sign;
    if (val > LONG_MAX || val < LONG_MIN) {
        return -1;
    }

    *out = val;
    return 0;
}
