#include <limits.h>
#include <string.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) {
        return -1;
    }
    if (strlen(s) == 0) {
        return -1;
    }
    int sign = 1;
    if (s[0] == '-') {
        sign = -1;
        s++;
    } else if (s[0] == '+') {
        s++;
    }
    if (strlen(s) == 0) {
        return -1;
    }
    long value = 0;
    int len = strlen(s);
    for (int i = 0; i < len; i++) {
        char c = s[i];
        if (c < '0' || c > '9') {
            return -1;
        }
        long digit = c - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        if (value > LONG_MAX) {
            return -1;
        }
    }
    *out = value * sign;
    return 0;
}
