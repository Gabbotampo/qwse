```c
#include <limits.h>
#include <ctype.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    long sign = 1;
    long value = 0;
    int i = 0;

    // Handle optional sign
    if (s[i] == '+') {
        i++;
    } else if (s[i] == '-') {
        i++;
        sign = -1;
    }

    // Must have at least one digit
    if (s[i] == '\0') {
        return -1;
    }

    // Parse digits
    while (s[i] != '\0') {
        if (!isdigit((unsigned char)s[i])) {
            return -1;
        }

        // Check for overflow before multiplying and adding
        // If value is already near LONG_MAX, the next digit might overflow
        if (sign == 1) {
            if (value > (LONG_MAX - (s[i] - '0')) / 10) {
                return -1;
            }
            value = value * 10 + (s[i] - '0');
        } else { // sign == -1
            // For negative, we check against LONG_MIN (-2147483648)
            // Since LONG_MIN is -2147483648, the magnitude check is slightly different
            // Actually, simpler: check if value * 10 + digit exceeds magnitude of LONG_MAX
            // But since we handle sign separately, we can just check against LONG_MAX magnitude
            // However, LONG_MIN is -2147483648, so if we have 2147483648 and sign is -1, it fits.
            // The tricky part is if we have 2147483649 with sign -1, it overflows.
            
            // Let's use a slightly different logic for negative:
            // We want to know if (value * 10 + digit) > 2147483647 (approx LONG_MAX magnitude)
            // But since we are building 'value' as positive magnitude, we compare against LONG_MAX.
            // Wait, if sign is -1, 'value' holds the magnitude.
            // If magnitude > 2147483647, it fits in long (as LONG_MIN).
            // If magnitude > 2147483648, it overflows.
            
            long next_val = value * 10 + (s[i] - '0');
            if (next_val > 2147483647) { // 2147483647 is INT_MAX, close enough for magnitude check
                // Actually, let's be precise.
                // If value was 214748364 (9 digits), next is *10 + digit.
                // We need to handle the specific case of 2147483648.
                
                // Re-evaluating:
                // If sign is 1: value goes up to 2147483647.
                // If sign is -1: value goes up to 2147483648 (since -2147483648 is valid).
                
                // Let's refine the check inside the loop:
                long digit = s[i] - '0';
                
                if (sign == 1) {
                    if (value > (LONG_MAX - digit) / 10) {
                        return -1;
                    }
                    value = value * 10 + digit;
                } else {
                    // For negative, the magnitude can go up to 2147483648
                    // So we check against 2147483648. But wait, what if the number is exactly 2147483648?
                    // It fits. What if it's 2147483649? It overflows to -2147483647.
                    // So the threshold is 2147483648.
                    // However, doing the math: (LONG_MAX - digit) / 10 works for positive.
                    // For negative, we can treat it similarly but the limit is slightly higher.
                    
                    // Simpler approach:
                    // If sign is -1, we can check if value * 10 + digit > 2147483648.
                    // But 2147483648 is not a standard constant unless we define it or use literals.
                    // Let's just use the same logic but adjust the threshold or use a helper.
                    
                    // Actually, let's just use the logic:
                    // If value > (Limit - digit) / 10.
                    // For positive limit (LONG_MAX), it's standard.
                    // For negative, the "limit" is effectively 2147483648.
                    
                    // Let's implement a specific check for negative numbers to be safe.
                    long next = value * 10 + digit;
                    if (next > 2147483648) { // 2147483648 is the max magnitude for signed long
                        return -1;
                    }
                    value = next;
                }
            }
            i++;
        }
        i++;
    }

    *out = value * sign;
    return 0;
}
```