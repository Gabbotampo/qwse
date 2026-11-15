<think>

</think>

```c
#include <limits.h>
#include <stdbool.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    long val = 0;
    int sign = 1;
    size_t i = 0;

    // Handle optional sign
    if (s[i] == '+' || s[i] == '-') {
        sign = (s[i] == '-') ? -1 : 1;
        i++;
    }

    // Must have at least one digit
    if (s[i] < '0' || s[i] > '9') {
        return -1;
    }

    // Parse digits with overflow/underflow checks
    while (s[i] >= '0' && s[i] <= '9') {
        long digit = s[i] - '0';

        // Check for overflow before multiplying by 10 and adding digit
        // For positive: if val > (MAX - digit) / 10, then overflow
        if (sign == 1) {
            if (val > (LONG_MAX - digit) / 10) {
                return -1;
            }
        } else {
            // For negative: if val < (MIN - digit) / 10, then underflow
            // Note: MIN is -2147483648, so we need to be careful with division
            if (val < (LONG_MIN - digit) / 10) {
                return -1;
            }
        }

        val = val * 10 + digit;
        i++;
    }

    // The whole string must be consumed
    if (i != 0 && s[i] != '\0') {
        return -1;
    }

    *out = val * sign;
    return 0;
}
```