<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and parses a decimal integer. The function should return 0 on success and -1 on error. Let's think about how to approach this.

First, the function needs to handle optional '+' or '-' sign. Then, one or more digits. Also, the entire string must be consumed, so if there are any extra characters, it's an error.

So, steps:

1. Check if the string is NULL or empty. If so, return -1.
2. Check the first character for sign. If it's '+' or '-', move to the next character. If it's neither, then it's the start of the digits.
3. Then, parse the digits. Need to make sure there's at least one digit.
4. While parsing digits, check if each character is a digit (0-9). If not, error.
5. Also, need to handle the value being within the range of long. But how to check that? Well, during parsing, we can accumulate the value and check for overflow.

So, for the digits part, we can loop through each character, convert to digit, and add to the value. But since long can be up to 2^63-1 (for signed), we need to check if the value exceeds the max or min.

But how to handle that? Let's think. For each digit, multiply the current value by 10 and add the digit. If during this process, the value exceeds LONG_MAX or is less than LONG_MIN, return error.

But since we're not using strtol, we need to implement this ourselves.

So, first, handle the sign. Let's have a sign variable, which is 1 for positive, -1 for negative. Then, process the digits.

Let's outline the steps:

- Check s is not NULL and has at least one character. If not, return -1.
- Initialize sign to 1.
- If first character is '-', sign = -1, and move to next character. If it's '+', move to next character. Else, proceed.
- Now, check that there's at least one digit. If the current position is beyond the string, error.
- Initialize value to 0.
- For each character in the digits:
   - Check if it's a digit (0-9). If not, error.
   - Convert to digit (c - '0').
   - Multiply current value by 10 and add the digit.
   - Check for overflow: if value exceeds LONG_MAX or is less than LONG_MIN (for negative numbers).
- After processing all digits, check if the entire string was consumed.
- If all good, multiply by sign and store in *out, return 0.
- Else, return -1.

Now, handling overflow. For example, when building the value, if during the process, the value exceeds LONG_MAX, then it's an error.

But how to check that? For example, if the current value is LONG_MAX / 10, and the next digit is 9, then multiplying by 10 would exceed LONG_MAX.

So, during each step, check:

if (value > LONG_MAX / 10) then overflow.

Similarly for negative numbers: if value < LONG_MIN / 10, then overflow.

But since we have a sign, we need to handle positive and negative cases.

Let me think. For positive numbers:

value = value * 10 + digit.

If value > LONG_MAX, then error.

For negative numbers, after sign is applied, the value is - (value). So during parsing, we can first parse the digits as positive, then apply the sign.

So, during the digit parsing, we can assume the value is positive, and then apply the sign at the end.

So, during the digit parsing:

value starts at 0.

for each digit:

   value = value * 10 + digit.

   if value > LONG_MAX, return error.

So, after parsing digits, if sign is -1, then value = -value.

But then, we need to check if the value is within the range of long. For example, if the parsed value is LONG_MAX and the sign is -1, then it's -LONG_MAX, which is within range.

So, the overflow check during the digit parsing ensures that the value is within the positive range, and then applying the sign will be within the long range.

So, the steps are:

Check the sign, then parse digits, checking for overflow.

Now, code steps:

First, check for s being NULL or empty. So:

if (s == NULL || *s == '\0') return -1;

Then, handle the sign.

char *p = s;

int sign = 1;

if (*p == '-') {
    sign = -1;
    p++;
} else if (*p == '+') {
    p++;
}

Now, check if p is at end of string. If so, then no digits, error.

if (*p == '\0') return -1;

Then, parse digits:

long value = 0;

while (*p != '\0') {
    if (*p < '0' || *p > '9') {
        return -1;
    }
    int digit = *p - '0';
    // Check for overflow
    if (value > LONG_MAX / 10) {
        return -1;
    }
    value = value * 10 + digit;
    p++;
}

After parsing all digits, check if p is at end of string. If not, then there are extra characters, return -1.

if (*p != '\0') return -1;

Then, apply sign:

value *= sign;

Then, store in *out.

return 0;

But wait, what about when the value is 0? For example, the string is "0".

But the code would parse that correctly.

Now, what about the case where the digits are "123456789012345" which is larger than LONG_MAX?

The code would check during the loop.

But what about the case where the digits are "0"?

It's valid.

Now, the code for the function:

Include headers: need to include stdio.h for the function, but since we are not using strtol, we need to include stdio.h for the function? Or maybe stdlib.h for LONG_MAX? Wait, the function uses long, so we need to include stdlib.h for LONG_MAX and LONG_MIN.

So, headers needed: stdlib.h for LONG_MAX and LONG_MIN, and stdio.h for the function? Or maybe just stdlib.h.

So, the function will need to include stdlib.h for LONG_MAX and LONG_MIN.

So, the code:

#include <stdlib.h>
#include <stdio.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    const char *p = s;

    if (*p == '-') {
        sign = -1;
        p++;
    } else if (*p == '+') {
        p++;
    }

    if (*p == '\0') {
        return -1;
    }

    long value = 0;
    while (*p != '\0') {
        if (*p < '0' || *p > '9') {
            return -1;
        }
        int digit = *p - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        p++;
    }

    if (*p != '\0') {
        return -1;
    }

    *out = value * sign;
    return 0;
}

Wait, but after the loop, p is at the end of the string. So, after the loop, check if p is at end. But in the loop, we check *p != '\0' and process each character. So, after the loop, p is at the end of the string. So the check after the loop is redundant? Because the loop runs until *p is '\0'.

Wait, let's think:

Initially, p is pointing to the first digit. The loop runs as long as *p is not '\0'. So, when the loop ends, p is at '\0'. So, after the loop, we don't need to check if *p is '\0' again. Because the loop would have exited when *p is '\0'.

Wait, in the code above, after the loop, the code checks if *p != '\0' and returns -1. But that's redundant. Because the loop is:

while (*p != '\0') { ... p++ }

So, after the loop, p is at '\0'. So the check after the loop is redundant. So, the code after the loop would have p pointing to the end of the string. So, the code after the loop can proceed.

So, the code after the loop is:

*out = value * sign;

return 0;

But wait, what if the digits are "123" and the loop processed all characters, and p is at '\0'?

Yes. So, the code after the loop is correct.

But what about when the digits are "123a"? Then, during the loop, the code checks if *p is a digit. So, when p is at 'a', the code returns -1.

So, the code is correct.

But what about the case where the string is "12345678901234567890" which is larger than LONG_MAX?

For example, LONG_MAX is 2^63 - 1 (for 64-bit long). So, if the digits are longer than that, the code will return -1.

So, the code seems correct.

Now, check the case where the string is "0" (valid), returns 0.

Another case: "-0" is valid, returns 0.

What about "123"? It returns 123.

What about "12345678901234567890"? If it's longer than the max long, returns -1.

Now, what about the case where the string is "123456789012345678901" (with more digits)?

The code will check during the loop: for each digit, check if value exceeds LONG_MAX / 10.

So, during the loop, when adding the next digit, the code checks if value > LONG_MAX /10. If yes, returns -1.

So that's correct.

Now, what about the case where the value is exactly LONG_MAX?

For example, if the string is "9223372036854775807" (assuming long is 64-bit).

Then, during the loop, the code will process each digit, and check for overflow. Since the value is exactly LONG_MAX, it's valid.

Now, for the case where the value is -LONG_MIN (e.g., -9223372036854775808), the code will parse the digits as positive, then apply the sign. So, if the digits are "9223372036854775808", then during the loop, when processing the last digit, the value would be 9223372036854775808, which is larger than LONG_MAX (which is 9223372036854775807). So, the code returns -1.

So, the code handles that.

Now, what about the case where the string is "1234567890123456789" (with 19 digits)? For a 64-bit long, the max is 9e18, which is 9223372036854775807. So, if the string is longer than that, the code returns -1.

So, the code seems correct.

Now, check the function parameters. The function returns -1 on error, and leaves *out unchanged. So, in case of error, the function returns -1, and the *out is not modified.

In the code, if any error occurs, the function returns -1, and *out remains as it was (initially 0, but if the function is called with a non-NULL out, it's not modified in case of error).

So, the code is correct.

Now, the code includes the headers. The function uses LONG_MAX, which is defined in stdlib.h. So, the code needs to include stdlib.h.

So, the code:

#include <stdlib.h>
#include <stdio.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    const char *p = s;

    if (*p == '-') {
        sign = -1;
        p++;
    } else if (*p == '+') {
        p++;
    }

    if (*p == '\0') {
        return -1;
    }

    long value = 0;
    while (*p != '\0') {
        if (*p < '0' || *p > '9') {
            return -1;
        }
        int digit = *p - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        p++;
    }

    *out = value * sign;
    return 0;
}

Wait, but after the loop, p is at the end of the string. So, the code doesn't need to check for that again. So, the code is correct.

Testing edge cases:

Case 1: s is "123", out is 123, returns 0.

Case 2: s is "-123", out is -123, returns 0.

Case 3: s is "+123", out is 123, returns 0.

Case 4: s is "0", out is 0, returns 0.

Case 5: s is "000", out is 0, returns 0.

Case 6: s is "123a", returns -1.

Case 7: s is "12345678901234567890" (with 20 digits), returns -1.

Case 8: s is empty, returns -1.

Case 9: s is "   123" (with leading spaces) → returns -1.

Case 10: s is "123 ", returns -1.

Case 11: s is "+-123" → returns -1 (after '+' and '-', the next character is '-', which is not a digit).

Case 12: s is "-0", returns 0.

Case 13: s is "1234567890123456789" (with 19 digits) → depends on the value. For 64-bit long, it's okay.

So, the code should handle all these cases.

Now, the code uses *p and checks for *p == '\0' after the sign. Then, in the loop, processes each digit. After the loop, p is at the end of the string. So, the code doesn't need to check again.

Thus, the code should be correct.
</think>

```c
#include <stdlib.h>
#include <stdio.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    const char *p = s;

    if (*p == '-') {
        sign = -1;
        p++;
    } else if (*p == '+') {
        p++;
    }

    if (*p == '\0') {
        return -1;
    }

    long value = 0;
    while (*p != '\0') {
        if (*p < '0' || *p > '9') {
            return -1;
        }
        int digit = *p - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        p++;
    }

    *out = value * sign;
    return 0;
}
```