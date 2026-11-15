```c
#include <limits.h>
#include <ctype.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || out == NULL) {
        return -1;
    }

    const char *p = s;
    int sign = 1;
    long val = 0;

    // Check for optional sign
    if (*p == '+') {
        p++;
    } else if (*p == '-') {
        sign = -1;
        p++;
    }

    // Check if at least one digit exists
    if (*p == '\0') {
        return -1;
    }

    // Process digits
    while (*p != '\0') {
        if (!isdigit((unsigned char)*p)) {
            return -1;
        }
        // Check for overflow/underflow before adding
        if (sign == 1) {
            // If val is already MAX_LONG, next digit must be <= 9
            // Actually simpler: check if val > (MAX_LONG - digit)
            long digit = *p - '0';
            if (val > (long)LONG_MAX - digit) {
                return -1;
            }
            val = val * 10 + digit;
        } else {
            // If val is already -MIN_LONG (abs value 9223372036854775808), next digit must be <= 8
            // But since we use signed long, -9223372036854775808 is the limit.
            // So if val is -9223372036854775808, we can take up to 8? 
            // Actually, let's just do: if val < -MIN_LONG/10, then current digit must be <= 8
            // But MIN_LONG is negative, so let's handle carefully.
            // Easier: track absolute value or just do the math.
            // Let's use the logic: if sign is -1, we are effectively checking against -LONG_MAX - 1
            // Wait, LONG_MIN is -9223372036854775808.
            // If current val is -9223372036854775808, and next digit is 9, it overflows.
            // So if val < (-(long)LONG_MAX - digit), wait, that's messy.
            
            // Let's use a cleaner approach:
            // If sign is -1, the "limit" is effectively -(LONG_MAX) - 1, but LONG_MIN is special.
            // Actually, standard trick: 
            // if (val < -((long)LONG_MAX - digit)) -> but this is tricky with negatives.
            
            // Simpler: 
            // If sign is -1, check if val is less than -(long)9223372036854775807 (approx).
            // Let's just do the multiplication and addition carefully.
            
            long digit = *p - '0';
            // We need: val * 10 + digit >= -LONG_MAX - 1 (conceptually)
            // Since we start at 0, the first few iterations are safe.
            // Condition: if val < -((long)9223372036854775807), then digit can be up to 8?
            // Let's use the specific check:
            // If sign is -1, the threshold is -(long)LONG_MAX - 1? No, LONG_MAX is 9...7, LONG_MIN is 9...8.
            // So if val is -9223372036854775808, next digit must be <= 8.
            
            // Re-evaluating:
            // Case 1: val is 0. 0 * 10 + digit = digit. Safe.
            // Case 2: val is 9. 9 * 10 + digit. Safe.
            // Case 3: val is 922337203685477580 (one less than MAX). Next digit must be <= 9.
            // Case 4: val is -922337203685477580 (one less than MIN in abs). Next digit must be <= 8?
            // Let's verify: -922337203685477580 * 10 = -9223372036854775800.
            // Add 8: -9223372036854775792. This fits in LONG_MIN (-9223372036854775808).
            // Add 9: -9223372036854775793. Also fits? 
            // Wait, -9223372036854775808 is the limit.
            // Let's try: -922337203685477580 (val) * 10 = -9223372036854775800.
            // Add 8: -9223372036854775792.
            // Add 9: -9223372036854775793.
            // Add 10 (if digit was 10, impossible).
            // So the threshold is slightly different for negative numbers because of the 8 at the end.
            
            // Robust check:
            // If sign == -1, check if val < -((long)9223372036854775807). 
            // Actually, let's just use the standard pattern:
            // if (sign == -1 && val < -((long)LONG_MAX - digit)) ... wait, this assumes symmetry.
            
            // Let's define a helper or just do the math:
            // If val is -9223372036854775808 (LONG_MIN), next digit must be <= 8.
            // If val is -922337203685477580, next digit can be 9.
            
            // Implementation:
            // Check if val < -(long)9223