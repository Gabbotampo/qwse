#include <limits.h>
#include <string.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    size_t len = strlen(s);
    if (len == 0) return -1;

    int sign = 1;
    size_t i = 0;

    if (s[i] == '+' || s[i] == '-') {
        sign = (s[i] == '-') ? -1 : 1;
        i++;
    }

    if (i >= len) return -1;

    long value = 0;
    while (i < len) {
        char c = s[i];
        if (c < '0' || c > '9') return -1;
        int digit = c - '0';

        if (value > LONG_MAX / 10) return -1;
        if (value == LONG_MAX / 10 && digit > 9) return -1;
        value = value * 10 + digit;
        i++;
    }

    if (i != len) return -1;

    *out = (long)(sign * value);
    return 0;
}
