<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and parses a decimal integer. Let me think about the requirements.

First, the function should handle an optional '+' or '-' at the start. Then one or more digits. The entire string must be consumed, no extra characters. If there's an error, return -1 and leave out unchanged. Also, no using strtol or similar functions.

So I can't use strtol, so I have to do it manually. Let me outline the steps.

First, check if the string is NULL. If s is NULL, return -1.

Then check if the string is empty. If length is zero, return -1.

Then, check the first character. It can be '+' or '-', or a digit. If it's '+' or '-', then we note the sign and move to the next character. If it's a digit, proceed. Otherwise, invalid.

Then, we need to parse the digits. For each character, check if it's a digit. If not, invalid. Also, collect the digits and convert them to a long. But need to handle overflow.

Wait, how to convert the digits to a long? Let's think. For each digit, multiply the current value by 10 and add the digit. But need to check if it exceeds the maximum long value.

What's the maximum value for a long? Well, in C, long can be 32 or 64 bits depending on the system. But the problem says value outside the range of long returns -1. So I need to check if the number is within LONG_MIN and LONG_MAX.

But how do I compute that without using strtol? Let's think.

Let me start by initializing a variable, say, value = 0. Then, for each digit character:

digit = c - '0'

value = value * 10 + digit

But during this process, if value exceeds LONG_MAX, then return -1.

Wait, but what about negative numbers? So after handling the sign, if the sign is negative, then after parsing the digits, we multiply by -1. But during the parsing, we need to check if the value exceeds LONG_MAX, and if the sign is negative, check if it's less than LONG_MIN.

So steps:

Check for NULL or empty string.

Check first character for sign.

Loop through the remaining characters, checking each is a digit. Also, during parsing, check for overflow.

Once all digits are parsed, check if the entire string was consumed.

So, let's outline the code.

Function parse_long(const char *s, long *out) {

    if (s == NULL) return -1;

    int sign = 1;

    int i = 0;

    // Check for sign

    if (s[i] == '-') {

        sign = -1;

        i++;

    } else if (s[i] == '+') {

        i++;

    }

    // Now check if we have digits

    if (i >= strlen(s)) { // after sign, no digits

        return -1;

    }

    long value = 0;

    while (s[i] != '\0') {

        if (!isdigit(s[i])) {

            return -1;

        }

        int digit = s[i] - '0';

        // Check overflow here

        if (value > LONG_MAX / 10) {

            return -1;

        }

        if (value == LONG_MAX / 10) {

            if (digit > 7) { // because 7*10 + ... ?

                return -1;

            }

        }

        value = value * 10 + digit;

        i++;

    }

    // Now check if we consumed the entire string

    if (i != strlen(s)) {

        return -1;

    }

    // Apply sign

    *out = sign * value;

    return 0;

}

Wait, but wait. What about the case where the digits are zero? Like "0" is valid. But the problem says one or more digits. So empty string after sign is invalid.

But in the code above, after handling the sign, we check if i is >= strlen(s). For example, if the string is "+", then after the sign, i is 1, and strlen(s) is 1. So i >= strlen(s) is true, returns -1. Which is correct.

But what if the string is "-0"? Then after sign, i is 1. Then check if i >= strlen(s)? The string is "-0", length is 2. So i=1, which is less than 2. Then proceed to parse digits. The digit is '0', which is okay. Then i becomes 2, which equals length. So that's okay.

But what about the case where the string is "+"? Then after sign, i is 1. Then check if i >= strlen(s) (which is 1). So returns -1. Correct.

But wait, the code checks if (i >= strlen(s)) after handling the sign. But what if the sign is present and then there are digits? For example, "+123". After handling the sign, i is 1. Then check if i >= strlen(s) (which is 4). No. Then proceed to parse digits.

So that's okay.

But how do we check the length? Because in the loop, we process each character. So after processing, if i is not equal to the length of s, then it's invalid. So in the code, after parsing all digits, we check if i equals the length of s. If not, return -1.

But in the code above, after handling the sign, we check if i >= len(s) (which would be the case if there are no digits). Then proceed to parse digits. So that's correct.

But wait, the code in the loop is while (s[i] != '\0')? That would process until the end of the string. So after that, i would be equal to the length of the string. So the check after the loop is redundant? Or maybe not.

Wait, suppose the string is "-123a". Then, during the loop, we process the '1','2','3', then i becomes 4. Then s[i] is 'a', which is not a digit. So returns -1. So the loop stops at 'a', and i is 4. Then after the loop, check if i equals the length of s. The length is 5. So 4 != 5, returns -1. Which is correct.

But if the string is "-123", then after parsing digits, i would be 3, and the length is 3. So after the loop, i is 3, which equals the length. So no problem.

Wait, but in the code above, after handling the sign, we check if i >= strlen(s). For example, if the string is "-1", then after handling the sign, i is 1. The length is 2. So i < len(s), so proceed. Then in the loop, process '1', i becomes 2. Then the loop ends. Then check if i == len(s) (2 == 2), okay.

But what if the string is "-123"? Then the loop runs for '1','2','3', i becomes 4 (assuming the string is "-123", length is 4). Then loop ends. Then check if i equals len(s), which is 4. So yes.

So the code after the loop checks if i equals the length of s. But during the loop, we process each character until the end. So if all characters are digits, then i would reach the end. Otherwise, if there's a non-digit, the loop breaks early.

So the code after the loop checks if i equals the length of s. That's correct.

Now, the overflow check. Let's think about how to check for overflow.

For example, if the current value is LONG_MAX / 10, and the next digit is 8, then multiplying by 10 would make it LONG_MAX + 8, which overflows.

So during each step:

value = value * 10 + digit.

We need to check if value * 10 + digit exceeds LONG_MAX.

But how to compute that without using strtol?

We can check if value > LONG_MAX / 10. If yes, overflow.

If value == LONG_MAX / 10, then check if digit > 7 (since 7*10 + ...).

Similarly for negative numbers. Wait, but in our code, we handle the sign after parsing. So during parsing, we are building the absolute value. Then apply the sign.

So for positive numbers, check if value exceeds LONG_MAX.

For negative numbers, check if value exceeds LONG_MAX / 10, etc.

Wait, let's think. Suppose we have sign = -1, and the digits are such that value is 10^18 (for example). Then the actual value is -10^18, which is within the range of long if LONG_MIN is <= -10^18.

But during the parsing, the value is built as positive, then multiplied by sign.

So during parsing, we need to check if the value is within the positive range, then apply the sign.

So for the overflow check during parsing:

If sign is positive, then value must be <= LONG_MAX.

If sign is negative, then value must be <= LONG_MAX / 10 (since multiplying by -1 gives >= -LONG_MAX).

Wait, no. Let me think again.

If the sign is negative, then the actual value is -value.

So for the value to be within the range of long, we need:

value <= LONG_MAX (since -value >= -LONG_MAX).

Wait, no. For example, if value is 1000000000000000000 (which is larger than LONG_MAX), then -value is less than -LONG_MAX, which is invalid.

So during parsing, when sign is negative, we need to check that value <= LONG_MAX.

But how?

Wait, the maximum value for a positive long is LONG_MAX. So when sign is positive, the parsed value must be <= LONG_MAX.

When sign is negative, the parsed value must be <= LONG_MAX (since -value >= -LONG_MAX).

Wait, no. For example, if sign is negative and value is 1000000000000000000 (which is larger than LONG_MAX), then -value is less than -LONG_MAX, which is invalid. So the check is that value must be <= LONG_MAX, regardless of sign.

Wait, no. Because if the sign is negative, then the actual value is -value. So for that to be >= LONG_MIN, we need -value >= LONG_MIN => value <= -LONG_MIN. But LONG_MIN is negative, so -LONG_MIN is positive. So for example, if LONG_MIN is -2^31, then -LONG_MIN is 2^31.

So if the parsed value is larger than 2^31, then even with a negative sign, it's out of range.

Wait, this complicates things. So the maximum value for a negative number is LONG_MIN. So for example, if the parsed value is 2^31 (assuming long is 32 bits), then with sign negative, it's -2^31, which is LONG_MIN. But if parsed value is 2^31 +1, then -value is -(2^31 +1) which is less than LONG_MIN.

So during parsing, the value must be such that:

if sign is positive: value <= LONG_MAX

if sign is negative: value <= -LONG_MIN (since -value >= LONG_MIN => value <= -LONG_MIN)

But what is -LONG_MIN? For example, if LONG_MIN is -2^31, then -LONG_MIN is 2^31.

So during parsing, when sign is negative, we need to check that value <= -LONG_MIN.

But how to compute that?

Alternatively, during parsing, we can check that the value is within [0, LONG_MAX] (for positive sign) or [0, -LONG_MIN] (for negative sign).

But how to compute that?

Wait, perhaps during parsing, we can check if the value is within the range of long when multiplied by the sign.

So, for each step, we need to check if value * sign would exceed the long range.

But since we're building the absolute value, perhaps we can check:

if sign is positive:

   if value > LONG_MAX → overflow.

if sign is negative:

   if value > (LONG_MAX / -sign) → overflow?

Wait, let's think again.

Suppose sign is negative. Then the actual value is -value.

We need -value >= LONG_MIN → value <= -LONG_MIN.

So, if value exceeds -LONG_MIN, then it's invalid.

But what is -LONG_MIN?

For example, if LONG_MIN is -2^31, then -LONG_MIN is 2^31.

So if the parsed value is 2^31, then with sign negative, it's -2^31 which is LONG_MIN. So that's okay.

But if the parsed value is 2^31 +1, then -value is -(2^31 +1) which is less than LONG_MIN, so invalid.

So during parsing, when sign is negative, we need to check if value exceeds (LONG_MAX - sign) ?

Wait, maybe it's easier to compute the maximum allowed value for the absolute value.

For positive sign: max allowed is LONG_MAX.

For negative sign: max allowed is -LONG_MIN.

But how to compute -LONG_MIN?

Well, LONG_MIN is -2^k for some k. So -LONG_MIN is 2^k.

So if the parsed value is more than 2^k, then with sign negative, it's invalid.

But how to compute that in code?

We can compute the maximum allowed value for the absolute value as follows:

max_abs = (sign == 1) ? LONG_MAX : (-LONG_MIN);

But how to get LONG_MIN and LONG_MAX?

We can use the <limits.h> header.

So in the code, we need to include <limits.h> to get LONG_MIN and LONG_MAX.

So, during the parsing, for each digit, we check:

if sign is positive:

   if value > LONG_MAX / 10 → overflow.

   if value == LONG_MAX / 10 and digit > LONG_MAX % 10 → overflow.

if sign is negative:

   if value > (-LONG_MIN) / 10 → overflow.

   if value == (-LONG_MIN)/10 and digit > (-LONG_MIN) % 10 → overflow.

Wait, but this depends on the sign.

Alternatively, we can compute the maximum allowed value for the absolute value:

max_abs = (sign == 1) ? LONG_MAX : (-LONG_MIN);

Then check if value * 10 + digit exceeds max_abs.

But how to check that?

For example, during each step, current value is value.

We have:

if (value > max_abs / 10) → overflow.

if (value == max_abs / 10) and (digit > max_abs % 10) → overflow.

So, in code:

long max_abs;

if (sign == 1) {

    max_abs = LONG_MAX;

} else {

    max_abs = -LONG_MIN;

}

Then, during each digit:

if (value > max_abs / 10) → return -1.

if (value == max_abs / 10) {

    if (digit > max_abs % 10) → return -1.

}

value = value * 10 + digit;

But how to compute max_abs?

But for the code, we need to include <limits.h> to get LONG_MIN and LONG_MAX.

So the code would look something like:

#include <limits.h>

#include <ctype.h>

int parse_long(const char *s, long *out) {

    if (s == NULL) return -1;

    int sign = 1;

    int i = 0;

    // Check for sign

    if (s[i] == '-') {

        sign = -1;

        i++;

    } else if (s[i] == '+') {

        i++;

    }

    // Check if there are digits

    if (i >= strlen(s)) {

        return -1;

    }

    long value = 0;

    long max_abs;

    if (sign == 1) {

        max_abs = LONG_MAX;

    } else {

        max_abs = -LONG_MIN;

    }

    while (s[i] != '\0') {

        if (!isdigit(s[i])) {

            return -1;

        }

        int digit = s[i] - '0';

        // Check overflow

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

Wait, but what about the case where the max_abs is negative? For example, if sign is negative, then max_abs is -LONG_MIN, which is positive.

Yes, because LONG_MIN is negative. So -LONG_MIN is positive.

So this code should handle both positive and negative signs.

But wait, what if the string is "-2147483648" on a 32-bit system? LONG_MIN is -2147483648. So max_abs for sign negative is -LONG_MIN = 2147483648. So when parsing the digits, the value would be 2147483648, which is equal to max_abs. Then sign * value is -2147483648, which is LONG_MIN. So that's okay.

But if the string is "-2147483649", then during parsing, the value would be 2147483649. Then, when checking:

max_abs is 2147483648.

value is 2147483649.

Check if value > max_abs / 10. Well, max_abs is 2147483648, so max_abs /10 is 214748364. So value is larger than that. So returns -1.

Which is correct.

So this code should handle the overflow correctly.

Now, what about the case where the string is "0"?

Then, after sign handling, i=0. Then check if i >= strlen(s) (which is 1). No. Then enter the loop. Process '0', digit is 0. Check if value (0) > max_abs /10. max_abs is LONG_MAX (since sign is positive). So 0 > LONG_MAX /10 is false. Then value becomes 0. Then i becomes 1, which equals the length. So returns 0, and *out is 0. Correct.

Another case: "123456789012345" on a 64-bit system where long is 64 bits. LONG_MAX is 9223372036854775807. So if the value is 123456789012345, which is less than LONG_MAX, then it's okay.

So this code should work.

Now, what about the case where the string is "123a"? Then during the loop, when processing 'a', returns -1.

Another case: "123" → returns 123, 0.

What about "-0"? Then sign is -1, value is 0. So *out is 0. Which is correct.

So the code seems correct.

But wait, in the code, after handling the sign, we check if i >= strlen(s). For example, if the string is "+", then after sign, i=1, and strlen(s) is 1. So i >= len(s) → returns -1. Correct.

But what if the string is "+" followed by digits? Like "+123". Then after sign handling, i=1. Then check if i >= len(s) (which is 4). No. Then proceed.

Now, what about the case where the string is empty? The code checks s == NULL first. Then, if s is not NULL, but empty. Then i=0. So after handling sign, i is 0. Then check if i >= len(s) (which is 0). So returns -1. Correct.

So the code seems to handle all cases.

Now, the headers needed: <limits.h> for LONG_MAX and LONG_MIN, <ctype.h> for isdigit.

Wait, but in the code above, we are using isdigit(s[i]). So need to include <ctype.h>.

So the code includes:

#include <limits.h>

#include <ctype.h>

But the problem says to include the headers needed. So that's correct.

Now, the function returns 0 on success, -1 otherwise. Leaves *out unchanged on error.

So this should satisfy the requirements.

Now, let me write the code as per the instructions.

Make sure to include the headers, and the function is named parse_long, takes const char *s and long *out.

So the code:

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
    long max_abs;
    if (sign == 1) {
        max_abs = LONG_MAX;
    } else {
        max_abs = -LONG_MIN;
    }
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

Wait, but in the code, the check for max_abs is done for each digit. But when sign is negative, max_abs is -LONG_MIN. For example, on a 32-bit system, LONG_MIN is -2147483648, so max_abs is 2147483648. So for value = 2147483648, which is equal to max_abs, then when multiplied by sign (-1), it's -2147483648, which is LONG_MIN. So that's okay.

But what about when max_abs is not divisible by 10?

For example, if max_abs is 2147483648 (which is 2^31). Then max_abs % 10 is 8. So if the current value is max_abs / 10 (which is 214748364), and the next digit is 8, then value *10 + digit is 214748364*10 +8 = 2147483648, which is equal to max_abs. So okay. If the digit is 9, then it's 214748364*10 +9 = 2147483649, which is larger than max_abs, so returns -1.

So the code handles that correctly.

Thus, this code should meet all the requirements.
</think>

```c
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
```