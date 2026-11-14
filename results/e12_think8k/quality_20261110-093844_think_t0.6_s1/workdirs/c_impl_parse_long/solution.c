#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    int len = 0;
    while (s[len]) len++;
    if (len == 0) return -1;

    int sign = 1;
    int i = 0;

    if (s[i] == '-') {
        sign = -1;
        i++;
    } else if (s[i] == '+') {
        i++;
    }

    if (i >= len) return -1;

    long result = 0;

    while (i < len) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        int digit = s[i] - '0';

        if (result > LONG_MAX / 10) {
            return -1;
        }
        if (result == LONG_MAX / 10 && digit > LONG_MAX % 10) {
            return -1;
        }

        result = result * 10 + digit;
        i++;
    }

    *out = sign * result;
    return 0;
}
