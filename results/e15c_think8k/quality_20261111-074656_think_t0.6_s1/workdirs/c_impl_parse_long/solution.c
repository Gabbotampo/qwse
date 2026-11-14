#include <limits.h>
#include <stddef.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    size_t start = 0;

    if (s[0] == '-') {
        sign = -1;
        start = 1;
    } else if (s[0] == '+') {
        start = 1;
    }

    long value = 0;
    for (size_t i = start; s[i] != '\0'; i++) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + (s[i] - '0');
    }

    if (value > LONG_MAX) {
        return -1;
    }

    *out = sign * value;
    return 0;
}
