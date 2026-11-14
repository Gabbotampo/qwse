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

    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        long new_value = value * 10 + (c - '0');
        if (new_value < 0 || new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}
