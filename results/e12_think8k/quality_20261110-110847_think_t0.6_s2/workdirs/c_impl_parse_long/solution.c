#include <string.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    size_t len = strlen(s);
    if (len == 0) return -1;
    int sign = 1;
    size_t i = 0;
    if (s[0] == '-' || s[0] == '+') {
        sign = (s[0] == '-') ? -1 : 1;
        i = 1;
    }
    long result = 0;
    for (size_t j = i; j < len; j++) {
        char c = s[j];
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        if (result > (LONG_MAX - digit) / 10) {
            return -1;
        }
        result = result * 10 + digit;
    }
    if (i == len) {
        return -1;
    }
    long value = result * sign;
    *out = value;
    return 0;
}
