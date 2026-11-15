```c
#include <stddef.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    const char *p = s;
    int negative = 0;

    // Handle optional leading sign
    if (*p == '+') {
        p++;
    } else if (*p == '-') {
        negative = 1;
        p++;
    }

    // Check if there is at least one digit
    if (*p == '\0') {
        return -1;
    }

    // Parse digits and accumulate value
    long result = 0;
    int overflow = 0;

    while (*p != '\0') {
        if (*p < '0' || *p > '9') {
            return -1;
        }

        int digit = *p - '0';

        // Check for overflow before multiplying and adding
        // For positive: if result > (LONG_MAX - digit) / 10, overflow
        // For negative: if result > (-(LONG_MIN + 1) - digit) / 10, overflow
        // We use a simpler approach: accumulate in a way that detects overflow

        // Check if result * 10 + digit > LONG_MAX (for positive)
        // or result * 10 + digit > -(LONG_MIN + 1) (for negative)
        // LONG_MAX is 2^31-1 for 32-bit long, but let's use generic approach

        // To avoid overflow in the check, we can compare against threshold
        long threshold;
        if (negative) {
            threshold = -(long)(LONG_MIN + 1);
        } else {
            threshold = LONG_MAX;
        }

        if (result > (threshold - digit) / 10) {
            overflow = 1;
            break;
        }

        result = result * 10 + digit;
        p++;
    }

    if (overflow) {
        return -1;
    }

    if (negative) {
        // Check if result exceeds -(LONG_MIN + 1)
        if (result > -(long)(LONG_MIN + 1)) {
            return -1;
        }
        result = -result;
    }

    *out = result;
    return 0;
}
```