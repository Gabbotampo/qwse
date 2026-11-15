```c
#include <limits.h>
#include <ctype.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    const char *p = s;
    int sign = 1;

    // Check for optional sign
    if (*p == '+') {
        p++;
    } else if (*p == '-') {
        p++;
        sign = -1;
    }

    // Must have at least one digit
    if (*p == '\0') {
        return -1;
    }

    long value = 0;

    while (*p != '\0') {
        if (!isdigit((unsigned char)*p)) {
            return -1; // Invalid character
        }

        // Check for overflow before adding
        // If sign is positive, max value is LONG_MAX
        // If sign is negative, max value is -(LONG_MIN)
        // We handle magnitude and apply sign at the end to simplify logic,
        // or check against the specific limit. Let's check magnitude.

        if (value > (long)(LONG_MAX - (*p - '0'))) {
            // Overflow if sign is positive, or if sign is negative and we are at the edge
            // Actually, let's just accumulate and check against limits dynamically
            // Or simpler: accumulate magnitude, then check.
            // But we need to handle the '9' case carefully.
            
            // Re-evaluating: 
            // If we just do value = value * 10 + digit:
            // Max long (signed) is typically 9,223,372,036,854,775,807
            // So if value is > 9... and next digit is > 7, we might overflow.
            
            // Let's do the standard accumulation check:
            // value * 10 must fit in long.
            // If sign is positive, limit is LONG_MAX.
            // If sign is negative, limit is -LONG_MIN (effectively LONG_MAX magnitude too, except for 8 vs 9? No, 2^63-1)
            // Wait, signed long is 2's complement. Range is -2^63 to 2^63-1.
            // Magnitude limit is 9,223,372,036,854,775,807.
            
            long digit = *p - '0';
            
            // Check if (value * 10 + digit) exceeds the magnitude limit
            // We can compute the limit based on sign.
            long limit = (sign == 1) ? LONG_MAX : -LONG_MIN;
            
            // To avoid overflow in the check itself, we can check:
            // if (value > (limit / 10)) then next digit must be <= (limit % 10)
            // But simpler: just compute and see.
            
            // Actually, the safest way without complex logic:
            // If sign is positive, max is LONG_MAX.
            // If sign is negative, max magnitude is -LONG_MIN.
            
            // Let's just accumulate.
            // Pre-check: if value is already at the "almost full" level.
            
            // Case 1: Positive sign. Max is ...807 (for 64 bit).
            // If value is 9... and digit is 9, next is 9...9.
            
            // Let's use the logic:
            // if (value > limit / 10) then we are at the critical point.
            
            if (value > limit / 10) {
                // We are at the point where the next digit determines overflow
                long next_val = (value * 10) + digit;
                // Since we checked limit/10, value*10 is safe.
                // Now add digit.
                // Wait, if value = 922337203685477580 (limit/10 approx)
                // 9223372036854775807 is the limit.
                // So if value > limit/10, the next digit can only push it so far.
                
                // Actually, let's just do the multiplication and addition.
                // The tricky part is ensuring the *result* fits.
                
                // Refined logic:
                // 1. Determine the magnitude limit based on sign.
                // 2. Loop: if (value > limit / 10) then next digit is constrained.
                // 3. Update value.
                
                // Let's restart the inner loop logic for clarity.
                // We need to handle the current digit 'd'.
                // Condition: value * 10 + d <= limit
                // <=> value <= (limit - d) / 10
                // This avoids overflow if we assume limit fits in long.
                
                long d = *p - '0';
                if (value > (limit - d) / 10) {
                    // Overflow or Underflow detected
                    return -1;
                }
                value = (value * 10) + d;
            } else {
                // Safe to multiply and add
                long d = *p - '0';
                value = (value * 10) + d;
            }
            
            p++;
        } else {
            // Safe path
            long d = *p - '0';
            value = (value * 10) + d;
            p++;
        }
    }

    // Apply sign
    if (sign == -1) {
        value = -value;
    }

    *out = value;
    return 0;
}
```