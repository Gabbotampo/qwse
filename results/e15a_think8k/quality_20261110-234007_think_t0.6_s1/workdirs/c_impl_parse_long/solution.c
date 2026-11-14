#include <string.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || s[0] == '\0') {
        return -1;
    }
    int sign = 1;
    int ptr = 0;
    if (s[0] == '+') {
        ptr = 1;
    } else if (s[0] == '-') {
        sign = -1;
        ptr = 1;
    }
    if (ptr >= strlen(s)) {
        return -1;
    }
    long value = 0;
    while (s[ptr] != '\0') {
        if (s[ptr] < '0' || s[ptr] > '9') {
            return -1;
        }
        int digit = s[ptr] - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        if (value > LONG_MAX) {
            return -1;
        }
        ptr++;
    }
    *out = sign * value;
    return 0;
}
