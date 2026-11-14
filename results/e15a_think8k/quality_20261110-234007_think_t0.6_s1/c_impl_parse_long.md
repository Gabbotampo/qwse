<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and returns 0 on success, -1 on error. The function should parse a decimal integer with optional + or - sign, followed by one or more digits. No spaces, whole string must be consumed. And I can't use strtol or similar functions. Alright.

First, I need to handle the optional sign. So check if the first character is '+' or '-'. Then process the digits. Also, need to make sure that the entire string is consumed, so after processing digits, the pointer should be at the end of the string.

Let me think about the steps:

1. Check if the input string is NULL or empty. If so, return -1.
2. Check the first character for sign. If it's '+' or '-', move to the next character.
3. Then process each subsequent character as a digit. For each digit, check if it's between 0-9.
4. While processing digits, also accumulate the value into the long. But need to handle overflow.
5. After processing all digits, check if the entire string is consumed. If not, return -1.
6. Also, check if the value is within the range of long. For example, if the number is larger than LONG_MAX or smaller than LONG_MIN, return -1.

So, first, check for NULL and empty string. If s is NULL, return -1. If s is empty (length 0), return -1.

Then, check the sign. Let's have a variable sign. If the first character is '+', sign is 1. If '-', sign is -1. Else, sign is 1. Then, increment the pointer to start processing digits.

Then, for each character in the remaining string, check if it's a digit. Also, accumulate the value. But how to handle the value?

We can start with value = 0. For each digit, multiply current value by 10 and add the digit. But need to check for overflow. For example, if the value exceeds LONG_MAX, return -1.

But how to check for overflow? For each digit, after adding, check if it's beyond the limit. Let's see:

The maximum value for long is LONG_MAX, which is 2^63 - 1 for signed long. So for each digit, we can check if the current value is greater than LONG_MAX / 10, then multiplying by 10 would exceed. Similarly for the minimum.

But since we have to process digits one by one, we can track the value as we go.

So, steps:

Initialize value to 0.

For each character in the digits:

- Check if it's a digit. If not, return -1.
- Convert the character to a digit (c - '0').
- Check if value > LONG_MAX / 10. If yes, then overflow. Return -1.
- value = value * 10 + digit.
- Also, check for underflow if sign is negative. For example, if value exceeds LONG_MAX / 10, then when multiplied by -1, it would be less than LONG_MIN.

Wait, the sign is applied after processing all digits. So after processing digits, multiply by sign.

So during processing digits, we can check for overflow. For example:

If the current value is more than LONG_MAX / 10, then adding another digit would overflow. So during each step:

For example, if sign is positive:

if (value > LONG_MAX / 10) then return -1.

Similarly for negative sign: if value > (LONG_MAX / 10) then when multiplied by -1, it would be less than LONG_MIN. So for negative sign, check if value > (LONG_MAX / 10) ?

Wait, let's think about the sign. Suppose the sign is -1. Then the value after processing digits is 'val', so the actual value is -val. So for the value to be >= LONG_MIN, -val >= LONG_MIN => val <= -LONG_MIN. So during processing, if the value exceeds LONG_MAX / 10, then even after multiplying by -1, it could be less than LONG_MIN.

So during processing digits, for each step:

Check if value > LONG_MAX / 10: if yes, overflow.

Check if value > (LONG_MAX - digit) / 10: then value * 10 + digit would overflow.

Wait, maybe it's better to check after each step.

For example, during processing:

value = value * 10 + digit.

if value > LONG_MAX: overflow.

But since we are processing digits one by one, maybe we can check after each step.

But how to handle the sign?

Let me think:

Suppose the sign is positive. So the value is positive. So during processing digits, we need to check if the value exceeds LONG_MAX. If it does, return -1.

If the sign is negative, then the value is negative. So after processing digits, the value is val, and the actual value is -val. So during processing, we need to check if val exceeds LONG_MAX (so that -val is less than LONG_MIN).

So during processing digits, for each step, we can check if the current value is beyond the limit.

So, for the digits processing:

Initialize value = 0.

for each digit in the digits part:

digit = c - '0'

if value > LONG_MAX / 10:

    return -1

value = value * 10 + digit

if value > LONG_MAX:

    return -1

But wait, if the sign is negative, then after processing, the value is val, and the actual value is -val. So if val > LONG_MAX, then -val < -LONG_MAX, which is less than LONG_MIN. So in that case, it's an underflow.

So during processing digits, we need to check if the value exceeds LONG_MAX (for sign positive) or if the value exceeds LONG_MAX (for sign negative, because then -val would be less than LONG_MIN).

So during processing digits, check for overflow.

So, during processing digits, for each step, check:

if value > LONG_MAX / 10:

    return -1

value = value * 10 + digit;

if value > LONG_MAX:

    return -1

But how to handle the sign?

Wait, the sign is applied after processing all digits. So the value is the absolute value. So during processing digits, the value is the absolute value. Then, after processing, multiply by sign.

So during processing digits, the value is the absolute value, so we check if it exceeds LONG_MAX. So for example, if the digits are 10000000000000000000 (which is 1e18), and the long is 64-bit (which can go up to 9e18 for signed long, but depends on the platform). So for 64-bit long, LONG_MAX is 9,223,372,036,854,775,807. So if the value exceeds that, it's overflow.

So during processing digits, check for overflow.

So the steps:

Check the sign, then process digits.

Now, for the digits part, we need to process all characters until the end of the string.

So, after the sign, we have to check that the rest of the string is all digits.

So, after the sign, the remaining characters must be digits. Also, there must be at least one digit.

So, for example, if the string is "+", then after sign, there are no digits. So return -1.

So, the function:

Check if s is NULL or empty: return -1.

Check the first character for sign.

Then, for the remaining characters, check if they are digits. Also, there must be at least one digit.

So, the code steps:

First, check if s is NULL. If yes, return -1.

Check if s is empty (s[0] is '\0') -> return -1.

Then, check for sign:

sign = 1;

if s[0] is '+', then sign = 1, increment pointer.

if s[0] is '-', then sign = -1, increment pointer.

Then, check if the remaining string is all digits and at least one digit.

So, for the remaining part, process each character:

Initialize value = 0.

for (i = 0; i < len; i++) {

    c = s[ptr + i];

    if (c < '0' || c > '9') return -1;

    digit = c - '0';

    // check overflow

    if (value > LONG_MAX / 10) return -1;

    value = value * 10 + digit;

    if (value > LONG_MAX) return -1;

}

Then, after processing all digits, check if the entire string is consumed.

So, the length of the string is len = strlen(s).

After processing the sign, the remaining length is len - 1 (if sign was present). Then, the digits must be len - 1 (if sign was present) or len (if no sign).

So, after processing the sign, the code must check that there are at least one digit.

So, for example, after the sign, the remaining string must have at least one digit.

So, after the sign, if the remaining string is empty, return -1.

So, code steps:

after handling sign, check if the current index is at the end of the string. If yes, return -1 (no digits).

So, for example:

if (s[ptr] is '\0') then return -1.

So, the code:

ptr = 0;

if (s[0] is '+' or '-'):

    ptr = 1;

if (ptr >= len) return -1;

then process digits starting at ptr.

So, for the digits part, check that each character is a digit.

Once all digits are processed, check if ptr is at len (i.e., the entire string is consumed).

So, after processing digits, the code must check that the current position is at the end of the string.

So, code steps:

after processing the digits, if the current position is not at the end, return -1.

So, in code:

after processing digits, check if the current index is equal to len.

So, in code:

after handling sign, process digits.

Now, during processing digits, for each character, check if it's a digit, and accumulate value.

Once all digits are processed, check if the entire string is consumed.

So, for example, if the string is "-123abc", after processing the sign and digits, the code would check that the remaining characters are digits, but 'a' is not, so return -1.

So, the code:

Now, code outline:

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

    // Now check if there are digits

    if (ptr >= strlen(s)) {

        return -1;

    }

    long value = 0;

    while (s[ptr] != '\0') {

        if (s[ptr] < '0' || s[ptr] > '9') {

            return -1;

        }

        int digit = s[ptr] - '0';

        // check overflow

        if (value > LONG_MAX / 10) {

            return -1;

        }

        value = value * 10 + digit;

        if (value > LONG_MAX) {

            return -1;

        }

        ptr++;

    }

    // Check if the entire string is consumed

    // After processing digits, ptr should be equal to len(s)

    // So, check if ptr == strlen(s)

    if (ptr != strlen(s)) {

        return -1;

    }

    *out = sign * value;

    return 0;

}

Wait, but in the code above, the loop is while (s[ptr] != '\0'), which processes each character. But after processing the digits, the ptr is incremented until the end.

But in the code above, the loop is:

while (s[ptr] != '\0') {

    process digit

    ptr++;

}

But that would process all characters until the end. So after the loop, ptr is at the end of the string. So the check for ptr == len(s) is redundant. Because the loop processes until the end.

Wait, for example, if the string is "123", then ptr starts at 0 (after sign processing). The loop runs while s[ptr] is not '\0'. So, ptr starts at 0, processes s[0], increments to 1, processes s[1], increments to 2, processes s[2], increments to 3. Then, s[3] is '\0', loop ends. So ptr is 3, which is equal to len(s) (3). So the check is redundant.

So the code can remove that check.

But what if the string is "123a"?

Then, in the loop, the code will process '1','2','3', then ptr is 3. s[3] is 'a', which is not a digit. So returns -1. So the loop processes digits until it finds a non-digit, and returns -1. So the code after the loop is not needed.

Wait, the loop is:

while (s[ptr] != '\0') {

    if (s[ptr] is not digit, return -1.

    process digit.

    ptr++;

}

So, the loop will process all characters until the end. So, after the loop, ptr is at len(s), and the entire string is processed.

So the code can proceed.

But what if the string is "123"?

Then, the loop runs for each character, and after processing, ptr is 3 (len(s) = 3), which is correct.

So, the code can proceed.

But then, in the code, after the loop, the ptr is at len(s), so the entire string is consumed. So the check for ptr == len(s) is redundant.

So, the code can be written as:

after handling the sign, check if ptr is beyond the string length (i.e., if after sign, there are no digits). For example, if the string is "+", then ptr is 1, which is equal to len(s) (1). So the loop will check s[ptr] (s[1] is '\0'), so loop runs once, which processes s[ptr] (which is '\0')? Wait, no.

Wait, the code:

after handling sign, ptr is 1 (for example, if the string is "+", then len(s) is 1. ptr is 1, which is equal to len(s). So the loop condition is s[ptr] != '\0' → s[1] is '\0', so loop doesn't run. So the code processes no digits. So, the code will return -1 because there are no digits.

So, in the code, after handling the sign, we need to check that there are digits. So, after handling the sign, if ptr >= len(s), then return -1.

So, in code:

after handling sign, check if ptr >= len(s) → return -1.

So, in code:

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

    // Check if after sign, there are digits

    if (ptr >= strlen(s)) {

        return -1;

    }

    long value = 0;

    while (s[ptr] != '\0') {

        if (s[ptr] < '0' || s[ptr] > '9') {

            return -1;

        }

        int digit = s[ptr] - '0';

        // Check overflow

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

But wait, what about the case where the string is "123"?

In that case, after handling the sign (ptr starts at 0), the code checks if ptr >= len(s) (0 >= 3 → false). Then, process digits. The loop runs for each character, and ptr is incremented to 3. Then, the loop ends. Then, *out is set to sign * value (1 * 123). Return 0.

Yes.

Another case: "-123".

ptr is 1. len(s) is 4 (assuming s is "-123"). ptr is 1, which is less than 4. Then process digits. ptr increments to 4. loop ends. *out is -123. correct.

Another case: "+123".

ptr is 1. len(s) is 4. process digits. ptr increments to 4. correct.

What about "123a"?

In the loop, when ptr is at 3 (s[3] is 'a'), the code returns -1.

What about "123"?

Yes.

What about "0"?

ptr is 0. len(s) is 1. ptr is 0 < 1. process digit. value is 0. loop ends. ptr is 1. *out is 0. correct.

What about "000"?

value is 0. correct.

What about "2147483648" (which is 2^31, which is 2147483648). For a 32-bit long, this is 2^31, which is 2147483648. For a 64-bit long, it's within range. So, the code would process it.

But if the value is larger than LONG_MAX, then code returns -1.

Now, the code checks for overflow during processing each digit.

But how to compute LONG_MAX?

In C, LONG_MAX is defined in <limits.h>.

So, the code needs to include <limits.h> for LONG_MAX.

So, in the function, the code uses LONG_MAX.

So, the function should include <limits.h> and <string.h> for strlen.

So, the headers needed are <limits.h> and <string.h>.

So, the code:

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

    // Check if after sign, there are digits

    if (ptr >= strlen(s)) {

        return -1;

    }

    long value = 0;

    while (s[ptr] != '\0') {

        if (s[ptr] < '0' || s[ptr] > '9') {

            return -1;

        }

        int digit = s[ptr] - '0';

        // Check overflow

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

Wait, but what about the case where the value is exactly LONG_MAX? For example, if the value is 2147483647 (for 32-bit long), then it's okay. The code checks if value > LONG_MAX / 10. So for example, when adding a digit, if value is 2147483647, and we multiply by 10 and add 7, then value becomes 2147483647 * 10 + 7 = 21474836477, which would be larger than LONG_MAX (which is 2147483647 for 32-bit). So the code would check during processing.

But in the code, during each step, after multiplying by 10 and adding the digit, we check if value > LONG_MAX. So that's correct.

Another case: if the value is 2147483647 (LONG_MAX), and we have a digit '0', then value is 2147483647 * 10 + 0 = 21474836470, which is larger than LONG_MAX (which is 2147483647). So code returns -1.

But for a 64-bit long, LONG_MAX is 9223372036854775807. So the code can handle that.

Now, check the case where the string is "-2147483648" (for 32-bit long, which is -LONG_MAX). The code would process the digits as 2147483648, and then multiply by -1. So the value is -2147483648.

But during processing, the code checks if value > LONG_MAX / 10. For 2147483648, LONG_MAX is 2147483647. So during processing, when the value is 2147483647, and the next digit is 8, then:

value = 2147483647, check if value > LONG_MAX / 10. LONG_MAX is 2147483647, so LONG_MAX / 10 is 214748364.7. So value (2147483647) is larger than that. So returns -1. So the code returns -1 for "-2147483648" because the value is 2147483648, which is larger than LONG_MAX (2147483647). So the code correctly returns -1 for that case.

But for a 64-bit long, the value is okay.

So, the code handles overflow correctly.

Now, what about the case where the string is "0"?

The code processes it as value 0, returns 0. Correct.

What about the string "123456789012345"?

Assuming that it is within the range of long, then code returns 0.

Now, code uses strlen(s) in the check after sign. But in the loop, the code uses s[ptr] != '\0' to process each character. So, for example, if the string is "123", then after processing, ptr is 3, which is equal to len(s).

Now, the code is correct.

But what about the case where the string is "12345678901234567890" (a very long number)?

The code will process each digit, check for overflow.

So, the code is correct.

Now, the code needs to include <string.h> for strlen, and <limits.h> for LONG_MAX.

So, the function includes those headers.

Now, the function returns -1 for errors.

Now, test cases:

Test case 1: s is "123", out is 123 → returns 0.

Test case 2: s is "-123", out is -123 → returns 0.

Test case 3: s is "+123", out is 123 → returns 0.

Test case 4: s is "0", out is 0 → returns 0.

Test case 5: s is "abc" → returns -1.

Test case 6: s is "12a" → returns -1.

Test case 7: s is "+" → returns -1 (no digits after sign).

Test case 8: s is "-0" → returns 0 (value is 0).

Test case 9: s is "2147483648" (for 32-bit long) → returns -1.

Test case 10: s is "9223372036854775807" (for 64-bit long) → returns 0.

So, the code should handle these cases.

Now, code includes the necessary headers.

So, the final code is:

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

But wait, in the code, the 'ptr' is an int, but in C, the type is int. For very long strings, the ptr can be up to the length of the string, which is fine.

Now, check for the case where the value is exactly LONG_MAX. For example, if the string is "2147483647" (for 32-bit long), the code processes it as value = 2147483647, which is correct. So, the code returns 0.

Now, the code is correct.

Another edge case: s is "12345678901234567890", which is a 20-digit number. For a 64-bit long, it's within range (LONG_MAX is 9e18). So the code processes it correctly.

Another case: s is "9223372036854775807" (which is 2^63 - 1, the maximum for 64-bit signed long). The code processes it correctly.

Another case: s is "9223372036854775808" (which is 2^63, exceeding LONG_MAX). The code will check during processing:

value starts at 9223372036854775807 (LONG_MAX). Then, next digit is 8. Check if value > LONG_MAX / 10. LONG_MAX is 9223372036854775807. LONG_MAX / 10 is 922337203685477580.7. So value is 9223372036854775807, which is larger than LONG_MAX / 10. So returns -1.

So code handles that.

Thus, the code should be correct.
</think>

```c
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
```