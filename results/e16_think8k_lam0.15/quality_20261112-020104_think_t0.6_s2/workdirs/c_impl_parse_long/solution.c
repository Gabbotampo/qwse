#include <limits.h>
#include <ctype.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    int sign = 1;
    int i = 0;
    if (s[i] == '-') {
        sign = -1;
        i++;
    } else if (s[i] == '+') {
        i++;
    }
    if (i >= strlen(s)) {
        return -1;
    }
    long value = 0;
    long max_abs = (sign == 1) ? LONG_MAX : -LONG_MIN;
    while (s[i] != '\0') {
        if (!isdigit(s[i])) {
            return -1;
        }
        int digit = s[i] - '0';
        if (value > max_abs / 10) {
            return -1;
        }
        if (value == max_abs / 10) {
            if (digit > max_abs % 10) {
                return -1;
            }
        }
        value = value * 10 + digit;
        i++;
    }
    if (i != strlen(s)) {
        return -1;
    }
    *out = sign * value;
    return 0;
}
