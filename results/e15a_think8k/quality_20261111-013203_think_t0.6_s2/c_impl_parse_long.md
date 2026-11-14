<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and parses a decimal integer. The function should return 0 on success and -1 on error. And I can't use strtol or similar functions. Let's think about how to approach this.

First, the input string must start with an optional '+' or '-'. Then it must have one or more digits. The entire string must be consumed, so if there's any extra characters, it's an error.

So steps for the function:

1. Check if the string is NULL or empty. If so, return -1.
2. Check the first character for sign. If it's '+' or '-', move to the next character. If it's neither, then check if it's a digit.
3. Then, iterate through the remaining characters to check if they are all digits. Also, track the value as we go.
4. After processing all digits, check if the entire string was consumed.
5. Also, handle the case where the number is out of the long range. But how to do that without using strtol?

First, let's handle the sign. Let's have a variable sign that is 1 for positive, -1 for negative. Default is positive.

Then, for the digits, we need to process each character, convert to a digit, and accumulate the value. But since long can be up to 2^63-1 (assuming 64-bit), we need to check if the value exceeds the limits.

So for each digit, we can multiply the current value by 10 and add the new digit. But we need to check for overflow.

For example, if the current value is 1e18, and we add another digit, it might overflow. So during processing, we need to check if the value exceeds LONG_MAX or is less than LONG_MIN.

So the steps:

- Check for sign.
- Check for digits.
- Process each digit, accumulating the value.
- Check for overflow during processing.
- After processing, check if the entire string was consumed.

Let me outline the code:

Function parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        if (*s == '-') {
            sign = -1;
        }
        s++;
    }

    long value = 0;
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        // Check for overflow here
        long new_value = value * 10 + (*s - '0');
        if (new_value < 0 || new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}

Wait, but what about the case where the string is empty after the sign? Like "-". Then the loop will process *s which is '\0', so the loop doesn't run. Then value is 0. So the result is 0 * sign, which is 0. But the string is "-". So the function would return 0, but the string is not valid because there's no digits. So the code above would return 0 for "-".

So the code needs to check that after the sign, there is at least one digit.

In the code above, after checking the sign, the loop starts processing the digits. So if the string is just "+", then after the sign, s is pointing to '\0', so the loop doesn't run. So value remains 0. Then *out is 0. But the string is "+", which is invalid because there are no digits. So the code returns 0, which is incorrect.

So we need to check that after the sign, there's at least one digit.

So in the code:

After handling the sign, check if s is now pointing to a '\0'. If so, return -1.

So:

    if (*s == '+' || *s == '-') {
        s++;
        if (*s == '\0') {
            return -1;
        }
    }

But then, in the loop, we need to process the digits. So the code:

    int sign = 1;
    if (*s == '+' || *s == '-') {
        if (*s == '-') {
            sign = -1;
        }
        s++;
        if (*s == '\0') {
            return -1;
        }
    }

    long value = 0;
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        // process digit
    }

But then, after the loop, we have to make sure that the entire string is processed.

Wait, the loop runs as long as *s is not '\0'. So after the loop, s is pointing to '\0', meaning the entire string was processed. So the code is okay.

But in the case where the string is "+", after handling the sign, s is pointing to '\0', so the code returns -1.

So that case is handled.

Now, what about the case where the string is "123"?

The code processes the digits, and after the loop, s is pointing to '\0', so returns 0.

Another case: "123a" would return -1.

Now, the overflow check. For example, if the number is 1e18, and the long is 2^63-1 (which is 9223372036854775807). So, when processing each digit, we need to check if the new value exceeds LONG_MAX.

But how to compute new_value? For example, value is 123, and next digit is 4, new_value is 1234.

But for each step, we can check if value * 10 + digit exceeds LONG_MAX.

But for value = LONG_MAX / 10, and digit is 9, then value * 10 + 9 is LONG_MAX.

So during processing, for each digit, we check if value * 10 + digit is within range.

But in the code above, the check is:

long new_value = value * 10 + (*s - '0');

if (new_value < 0 || new_value > LONG_MAX) return -1;

But what about when value is negative? Because if the sign is negative, the value is negative, but during processing, the code is adding digits. For example, if the string is "-123", then after sign, value is 123. But if the string is "-1234567890123456789", which is larger than LONG_MAX, then the code would detect it.

Wait, the code for the sign is handled before processing the digits. So the value is positive, and then multiplied by sign at the end.

So during processing, the value is positive. So the overflow check for new_value is correct.

But what about when the value is 0 and the digit is 0? For example, "0" is valid.

So the code for the loop:

Initially, value is 0. Then for each digit, new_value is value * 10 + digit.

So for "0", the loop runs once, new_value is 0, which is okay.

But what about the case where the value is 0 and the next digit is 0, like "00"?

The code will process the digits, and value becomes 0, then 0 again. So it's okay.

Now, the code needs to check for overflow. For example, if the value is 1000000000000000000 (which is 1e18), and the next digit is 0, then new_value is 1e18 * 10 + 0 = 1e19. If LONG_MAX is 9e18, then it's overflow.

So the code checks if new_value exceeds LONG_MAX.

But how to compute that?

In C, the LONG_MAX is defined in limits.h. So the code needs to include limits.h to use LONG_MAX.

So the function will need to include <limits.h> for LONG_MAX.

So the code:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        if (*s == '-') {
            sign = -1;
        }
        s++;
        if (*s == '\0') {
            return -1;
        }
    }

    long value = 0;
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        long new_value = value * 10 + (*s - '0');
        if (new_value < 0 || new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}

Wait, but what about when the value is 0 and the string is "0"?

Yes, it's valid. The code processes the digit, value is 0, then returns 0.

Another case: "1234567890123456789" (which is 1.234567890123456789e18). If LONG_MAX is 9223372036854775807 (which is 9.223372036854775807e18), then this number is less than LONG_MAX, so it's okay.

But if the number is 9223372036854775808 (which is 2^63), then it's beyond LONG_MAX, so it would return -1.

But how does the code handle that?

Let's see. For example, value is 922337203685477580 (which is 9.22337203685477580e17), and the next digit is 8. Then new_value is 922337203685477580 * 10 + 8 = 9223372036854775808, which is exactly 2^63. If LONG_MAX is 9223372036854775807, then new_value is larger than LONG_MAX, so returns -1.

Yes.

But what about when the value is 0 and the digits are all 0? Like "000".

The code will process each digit, and value remains 0. Then returns 0. Which is correct.

Now, check for the case where the string is "0" (valid), returns 0.

Now, what about the case where the string is "1234567890123456789" and it's within the long range?

The code will process it correctly.

Now, what about the case where the string is "12345678901234567890" (which is 1.234567890123456789e19, which is larger than LONG_MAX (which is 9.223372036854775807e18)), then the code would return -1.

So the code seems to handle that.

Now, check the code for the case where the string is "123a" (invalid character). The code returns -1.

Another case: "123" (valid) returns 0.

Now, what about the case where the string is "12345678901234567890" (which is 12345678901234567890), which is larger than LONG_MAX. The code will detect overflow during processing.

Now, the code uses the variable 'value' as a long. So during processing, when multiplying by 10, if the value is already large, the new_value could overflow. For example, if value is LONG_MAX / 10, and the next digit is 9, then new_value is value * 10 + 9 = LONG_MAX, which is okay. But if the next digit is 1, then new_value is LONG_MAX + 1, which is overflow.

So the code checks new_value > LONG_MAX, which is correct.

But what about when value is 0, and the next digit is 0? It's okay.

Now, the code includes the check for *s == '\0' after the sign. So for the case where the sign is present but no digits, like "+", returns -1.

Now, what about the case where the string is "-0"? The code processes it as sign -1, then digits '0'. The value is 0, so *out is -0, which is 0. Which is correct.

Now, what about the string "0"? The code processes it as value 0, returns 0.

So the code seems to handle all cases.

Now, the headers needed: the function uses LONG_MAX, so need to include limits.h. Also, the function uses the standard library headers, so include stdlib.h? Well, the code doesn't use any functions from stdlib.h, so only limits.h is needed.

So the code should include:

#include <limits.h>

But what about the function's return type? The function returns int, which is okay.

So the code:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        if (*s == '-') {
            sign = -1;
        }
        s++;
        if (*s == '\0') {
            return -1;
        }
    }

    long value = 0;
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        long new_value = value * 10 + (*s - '0');
        if (new_value < 0 || new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}

But wait, what about when the value is 0 and the digits are all 0? Like "0000", the code returns 0, which is correct.

Another case: "1234567890123456789" (assuming it's within LONG_MAX).

Now, what about when the string is "9223372036854775807" (which is LONG_MAX), the code will process it correctly.

But during processing, when adding the last digit, new_value is exactly LONG_MAX, which is allowed.

Now, what about the case where the string is "9223372036854775808", which is 1 more than LONG_MAX. The code will check new_value and return -1.

So the code seems to handle all the cases.

Now, check the code for the case where the string is "123", which is valid. The code processes each digit, and returns 0.

Now, what about the case where the string is "12345678901234567890" (12345678901234567890). Let's compute if it's larger than LONG_MAX.

LONG_MAX is 9223372036854775807.

So 12345678901234567890 is 1.234567890123456789e19, which is larger than LONG_MAX. So during processing, when the value is 922337203685477580 (which is 9.22337203685477580e18) and the next digit is 8, new_value is 922337203685477580 * 10 + 8 = 9223372036854775808, which is larger than LONG_MAX. So returns -1.

Yes.

Now, the code also checks for new_value < 0. For example, if the value is -1 (but that's only possible if the sign is negative and the digits are processed as positive. Wait, no. The sign is handled before processing the digits. The value is positive during processing. So new_value can't be negative. So the check for new_value < 0 is redundant?

Wait, the code has:

if (new_value < 0 || new_value > LONG_MAX) return -1;

But during processing, value is positive, and the new_value is value * 10 + digit. Since value is positive, and digit is 0-9, new_value is positive. So new_value can't be negative. So the check for new_value < 0 is redundant. So we can remove that.

But why is it there? Maybe during the first iteration, value is 0, and digit is 0. new_value is 0, which is okay. But if the value is negative, then new_value can be negative. But in the code, the value is processed after the sign. So the value is positive.

Wait, the code processes the digits as a positive value, then multiplies by sign. So during processing, value is positive. So new_value is positive. So the check for new_value < 0 is redundant. So we can remove that.

So the code can be modified to:

if (new_value > LONG_MAX) return -1;

Which would be sufficient.

So the code becomes:

    long new_value = value * 10 + (*s - '0');
    if (new_value > LONG_MAX) {
        return -1;
    }

But what about when the value is 0 and the digit is 0? new_value is 0, which is okay.

So the code can be optimized by removing the check for new_value < 0.

But in the original code, it's included. So maybe the code was written to handle negative values during processing. But in this case, value is always positive.

So why is the code checking new_value < 0?

Because if the value is negative, then new_value can be negative. But during processing, the value is positive.

So the check for new_value < 0 is redundant. So the code can be modified to remove that.

So the code becomes:

        long new_value = value * 10 + (*s - '0');
        if (new_value > LONG_MAX) {
            return -1;
        }

But why? Because value is positive, and digit is 0-9, so new_value is positive.

So the code can be adjusted.

So the code will have:

        long new_value = value * 10 + (*s - '0');
        if (new_value > LONG_MAX) {
            return -1;
        }

But what about when the value is 0 and the digit is 0? new_value is 0, which is okay.

So the code is now more efficient.

So the code:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        if (*s == '-') {
            sign = -1;
        }
        s++;
        if (*s == '\0') {
            return -1;
        }
    }

    long value = 0;
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        long new_value = value * 10 + (*s - '0');
        if (new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}

This should handle all cases.

Now, test the code:

Test case 1: s is "123", out is 123 → returns 0.

Test case 2: s is "-123", out is -123 → returns 0.

Test case 3: s is "+123", out is 123 → returns 0.

Test case 4: s is "0" → returns 0.

Test case 5: s is "000" → returns 0.

Test case 6: s is "+" → returns -1 (after sign, s is '\0').

Test case 7: s is "12a" → returns -1.

Test case 8: s is "12345678901234567890" (if it's over LONG_MAX) → returns -1.

Test case 9: s is "9223372036854775807" → returns 0.

Test case 10: s is "9223372036854775808" → returns -1.

All these cases should be handled.

Now, what about when the string is "123456789012345678901234567890" (very long) and exceeds LONG_MAX?

Yes, the code returns -1.

Now, what about when the string is "1234567890123456789012345678901234567890" (longer than the max digits allowed for long)?

The code will process each digit, and during processing, new_value will exceed LONG_MAX, so returns -1.

So the code should handle all cases.

Thus, the code should be correct.
</think>

```c
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        if (*s == '-') {
            sign = -1;
        }
        s++;
        if (*s == '\0') {
            return -1;
        }
    }

    long value = 0;
    while (*s != '\0') {
        if (*s < '0' || *s > '9') {
            return -1;
        }
        long new_value = value * 10 + (*s - '0');
        if (new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}
```