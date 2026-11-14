<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and returns 0 on success, -1 on error. The function should parse a decimal integer with optional sign, no spaces, and the whole string must be consumed. Also, can't use strtol or similar functions. Let's think about how to approach this.

First, check if the input string is NULL or empty. If s is NULL, return -1. If the string is empty, also return -1.

Then, handle the optional sign. Check if the first character is '+' or '-'. If it is, we'll note the sign and move to the next character. But we have to make sure that there's at least one digit after the sign.

Next, process the digits. We need to read each character, check if it's a digit. For each digit, we'll convert it to a value and accumulate the number. But we also have to check if the number is within the range of long. Since long can be 32 or 64 bits, but the problem says to check for value outside the range. So for a 32-bit long, the range is -2^31 to 2^31-1. For 64-bit, it's larger. But since the problem says to check for value outside the range of long, we need to handle that.

But how to handle the conversion without using strtol? Let's think:

We can loop through each character in the string, after the sign. For each digit, we can multiply the current value by 10 and add the digit. But we have to check for overflow.

So, for example, if the current value is 2^31-1 and we add another digit, it would overflow. So we need to check if the value exceeds the maximum long value, or is less than the minimum.

But how to do that? Let's think about the steps:

Initialize a variable 'result' to 0. Also, have a sign variable (1 for positive, -1 for negative). Then, for each digit in the string:

result = result * 10 + (digit - '0');

But during this process, if the result exceeds the max long, return error.

So, for a 32-bit long, max is 2^31-1 = 2147483647. If the result exceeds that, it's an error.

Similarly, for negative numbers, min is -2^31 = -2147483648. So if the result is less than that, it's an error.

But wait, the problem says "long" which can be 32 or 64 bits. However, since the function is supposed to check for value outside the range of long, we need to handle both cases. But since C's long is platform-dependent, but the function should check for the range of long. So, for the purposes of this function, we can assume that the long is 32 bits, as per the C standard. Wait, no, in C, the size of long can vary. But the function is supposed to check if the value is outside the range of long. So, we need to check against the minimum and maximum values of long.

But how do we get those values? Well, in C, we can use LONG_MIN and LONG_MAX from <limits.h>. So, we should include that header.

So, the steps for the function:

1. Check if s is NULL. If yes, return -1.

2. Check if the string is empty. If yes, return -1.

3. Check the first character for sign. If it is '+' or '-', set sign accordingly and move to next character.

4. Now, process each subsequent character as digits. For each digit:

   a. Check if it's a digit (0-9). If not, return -1.

   b. Convert to numeric value.

   c. Multiply current result by 10 and add the digit.

   d. Check if during this process, the result exceeds LONG_MAX or is less than LONG_MIN (if sign is negative).

5. After processing all digits, check if the entire string was consumed. If not, return -1.

So, for example, if the string is "123", then after processing, the index should be at the end of the string.

So, the function will need to track the current position in the string. Let's think about the code structure.

Initialize index i to 0.

Check if s[i] is '+' or '-', then i increments.

Then, process digits:

for (i = start; i < len; i++) {
   check if s[i] is digit.
}

Wait, but the string may have leading sign, then digits. So, after handling the sign, we need to process the digits.

So, the code steps:

Check for sign:

sign = 1;

if (s[0] == '-') {
    sign = -1;
    i = 1;
} else if (s[0] == '+') {
    i = 1;
}

Then, process digits starting from i.

But also, after the sign, there must be at least one digit. So, if after the sign, there are no more characters (i.e., the string is just "+" or "-"), then it's invalid.

So, after handling the sign, check if i is beyond the string length. If so, return -1.

Then, process each digit:

result = 0;

while (i < len) {
    if (s[i] < '0' || s[i] > '9') {
        return -1;
    }
    int digit = s[i] - '0';
    result = result * 10 + digit;
    i++;
}

But during this process, we have to check for overflow.

So, for each step, after adding the digit, check if result is greater than LONG_MAX or less than LONG_MIN (depending on sign).

But how to check for overflow?

Let's think: for positive numbers, if during the calculation, result exceeds LONG_MAX, then it's an error.

For negative numbers, after applying the sign, check if it's less than LONG_MIN.

But how to handle that?

Let me think:

Suppose the sign is positive. We process the digits, and during processing, if result exceeds LONG_MAX, return error.

If the sign is negative, then after processing the digits, the value is -result. So during processing, check if result exceeds LONG_MAX. Because if result is greater than LONG_MAX, then -result would be less than LONG_MIN (assuming long is 32 bits).

So, in code:

after processing the digits, the value is sign * result.

So during processing, we need to check if result exceeds LONG_MAX (for positive sign) or if result exceeds LONG_MAX (for negative sign as well, since sign * result would be less than LONG_MIN).

Wait, let's take an example:

If sign is negative, and result is 2147483648 (which is 2^31), then sign * result is -2147483648, which is LONG_MIN for 32-bit long.

But if result is 2147483649, then sign * result is -2147483649, which is less than LONG_MIN, so it's an error.

So, during processing, for both sign cases, we need to check if result exceeds LONG_MAX.

So, for the code:

We can have a variable result, and during each step, check if result * 10 + digit would overflow.

But how to check that?

For example, during each step, before multiplying by 10 and adding the digit, check if result > LONG_MAX / 10. If so, then multiplying by 10 would overflow.

Similarly, if result == LONG_MAX / 10, and the digit is greater than 9, then overflow.

Same for the case when result is negative, but since we're dealing with positive numbers first (digits are processed as positive), then after sign is applied.

So, during processing digits, we can check for overflow.

So, code steps:

Initialize result to 0.

for each digit in the digits part:

digit = s[i] - '0'

if (result > LONG_MAX / 10) {
    return -1;
} else if (result == LONG_MAX / 10 && digit > 9) {
    return - 1;
}

result = result * 10 + digit;

Similarly, for the negative case, after processing the digits, we check if the result is greater than LONG_MAX, then multiply by sign.

But for the sign, the code would be:

value = sign * result;

if (value < LONG_MIN || value > LONG_MAX) {
    return -1;
}

So, in code:

After processing all digits, check if sign * result is within the range.

But how to handle that?

Let me think: during the processing of digits, we need to check for overflow. So, for example, if the digits are "2147483648", then during processing, when result is 214748364, and digit is 8, then:

result * 10 is 2147483640, plus 8 is 2147483648. Which is 2^31, which is larger than LONG_MAX (2147483647). So, in that case, the code should return -1.

So, during the processing of each digit, we need to check if the current result * 10 + digit would exceed LONG_MAX.

So, the code for checking overflow during processing digits is:

if (result > LONG_MAX / 10) {
    return -1;
}
if (result == LONG_MAX / 10 && digit > LONG_MAX % 10) {
    return -1;
}

Similarly for the case where the sign is negative. But since the code is processing the digits as positive, then after sign is applied, the value could be negative.

So, after processing all digits, the code will have:

value = sign * result;

then check if value is within the range of long.

But since the code already checked that result is within the range of long (positive), then multiplying by sign would be within the range.

Wait, no. For example, if sign is negative and result is LONG_MAX, then value is -LONG_MAX, which is within the range of long (assuming long is 32 bits). But if sign is negative and result is LONG_MAX + 1, then value is - (LONG_MAX +1), which is less than LONG_MIN.

But during processing digits, we check for result exceeding LONG_MAX. So, if the code processes the digits and result is <= LONG_MAX, then sign * result will be between -LONG_MAX and LONG_MAX, which is valid.

So, the code for checking overflow during processing digits is sufficient.

Thus, the steps are:

Check for sign, process digits, check for overflow during processing, then check if the entire string is consumed.

Now, the code structure:

#include <limits.h> // for LONG_MIN and LONG_MAX

int parse_long(const char *s, long *out) {
    if (!s) return -1; // NULL string
    int len = 0;
    while (s[len]) len++; // get length of string
    if (len == 0) return -1; // empty string

    int sign = 1;
    int i = 0;

    // handle sign
    if (s[i] == '-') {
        sign = -1;
        i++;
    } else if (s[i] == '+') {
        i++;
    }

    // check if after sign, there are any digits
    if (i >= len) return -1; // no digits after sign

    long result = 0;

    while (i < len) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        int digit = s[i] - '0';

        // check for overflow
        if (result > LONG_MAX / 10) {
            return -1;
        }
        if (result == LONG_MAX / 10 && digit > LONG_MAX % 10) {
            return -1;
        }

        result = result * 10 + digit;
        i++;
    }

    // after processing all digits, check if entire string was consumed
    // (i == len)

    // compute value
    long value = sign * result;

    // check if value is within range (should be already checked)
    // but in case of sign * result being out of range?

    // For example, if sign is -1 and result is LONG_MAX, then value is -LONG_MAX, which is valid.
    // So the overflow check during processing digits ensures that result is within LONG_MAX.

    // So value is within the range.

    *out = value;
    return 0;
}

Wait, but what if the string is "-123456789012345" (long is 32 bits, which is 2^31-1 = 2147483647). So, the result would be 123456789012345, which is way bigger than LONG_MAX. So during processing, the code would check for overflow.

Yes. So during the processing of the digits, the code checks for overflow.

But what about when the string is "1234567890123456789" (a very long number)? The code will check each step for overflow.

So, the code should handle that.

Now, let's test some cases.

Case 1: s is "123", out is 123, returns 0.

Case 2: s is "-123", returns 0.

Case 3: s is "+123", returns 0.

Case 4: s is "0", returns 0.

Case 5: s is "0123" (leading zero), but according to the problem statement, it's allowed as long as it's a valid decimal integer. So the code will process it as 123, which is correct.

Case 6: s is "123a", returns -1.

Case 7: s is "1234567890123456789" (long is 32-bit, which is 2^31-1=2147483647). The code will process each digit, and during processing, when it reaches 2147483648, it will check if result > LONG_MAX /10. For example, when result is 214748364, digit is 8: 214748364 *10 + 8 = 2147483648, which is 2^31. Since LONG_MAX is 2147483647, this will be overflow. So returns -1.

Another case: s is "2147483648" (for 32-bit long), returns -1.

Now, code:

But in the code, the loop is:

while (i < len) {
    check if s[i] is digit
    process
}

So, after processing all digits, the code checks if i is equal to len.

But what if the string is "1234" (len is 4), and the loop processes all 4 digits. So i will be 4, which is equal to len.

So, the code is correct.

Now, what about the case where the string is "1234567890" (which is 1,234,567,890, which is within 32-bit long? Let's see:

LONG_MAX is 2,147,483,647. So 1,234,567,890 is less than that. So code returns 0.

Now, the code is correct.

Now, the code needs to include headers. The code uses LONG_MAX and LONG_MIN, so include <limits.h>.

Also, the code uses the 'long' type, so include <limits.h> is needed.

So the function is:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    int len = 0;
    while (s[len]) len++;
    if (len == 0) return -1;

    int sign = 1;
    int i = 0;

    if (s[i] == '-') {
        sign = -1;
        i++;
    } else if (s[i] == '+') {
        i++;
    }

    if (i >= len) return -1;

    long result = 0;

    while (i < len) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        int digit = s[i] - '0';

        if (result > LONG_MAX / 10) {
            return -1;
        }
        if (result == LONG_MAX / 10 && digit > LONG_MAX % 10) {
            return -1;
        }

        result = result * 10 + digit;
        i++;
    }

    *out = sign * result;
    return 0;
}

Wait, but what if the string is "1234567890123456789" (long is 32 bits), then during processing, the code will detect overflow.

Now, what about the case where the string is "2147483648" (for 32-bit long):

Processing digits:

result starts at 0.

digit 2: result is 2.

digit 1: 21.

digit 4: 214.

digit 7: 2147.

digit 4: 21474.

digit 8: 214748.

digit 3: 2147483.

digit 6: 21474836.

digit 4: 214748364.

digit 8: 214748364 * 10 + 8 = 2147483648.

At this point, result is 2147483648. LONG_MAX is 2147483647.

So during processing, when the digit is 8, result is 214748364 (before adding 8):

Check if result > LONG_MAX / 10.

LONG_MAX / 10 is 214748364 (since 2147483647 / 10 is 214748364.7, so integer division is 214748364).

So result is 214748364, which is equal to LONG_MAX / 10.

digit is 8.

Check if digit > LONG_MAX % 10.

LONG_MAX % 10 is 7 (since 2147483647 % 10 is 7).

digit is 8, which is >7. So returns -1.

Thus, correct.

Another case: s is "2147483647" (valid), returns 0.

Now, code seems correct.

Now, check for empty string: returns -1.

Check for NULL: returns -1.

Check for "-123": returns 0.

Check for "+0": returns 0.

Check for "0": returns 0.

Check for "123abc": returns -1.

Check for "1234567890123456789": returns -1.

Now, code should handle all these cases.

Now, code is written. Need to include <limits.h> for LONG_MAX and LONG_MIN.

So, the code is:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    int len = 0;
    while (s[len]) len++;
    if (len == 0) return -1;

    int sign = 1;
    int i = 0;

    if (s[i] == '-') {
        sign = -1;
        i++;
    } else if (s[i] == '+') {
        i++;
    }

    if (i >= len) return -1;

    long result = 0;

    while (i < len) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        int digit = s[i] - '0';

        if (result > LONG_MAX / 10) {
            return -1;
        }
        if (result == LONG_MAX / 10 && digit > LONG_MAX % 10) {
            return -1;
        }

        result = result * 10 + digit;
        i++;
    }

    *out = sign * result;
    return 0;
}

Now, check for cases where the string is "1234567890123456789" (long is 64 bits). For example, if long is 64 bits, then the code would process it correctly. But the code uses LONG_MAX, which for 64-bit long is 9e18, so the code will handle it.

So the code should be correct.

Now, the code doesn't use strtol, etc. It's all manual.

Thus, the code should be correct.
</think>

```c
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    int len = 0;
    while (s[len]) len++;
    if (len == 0) return -1;

    int sign = 1;
    int i = 0;

    if (s[i] == '-') {
        sign = -1;
        i++;
    } else if (s[i] == '+') {
        i++;
    }

    if (i >= len) return -1;

    long result = 0;

    while (i < len) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        int digit = s[i] - '0';

        if (result > LONG_MAX / 10) {
            return -1;
        }
        if (result == LONG_MAX / 10 && digit > LONG_MAX % 10) {
            return -1;
        }

        result = result * 10 + digit;
        i++;
    }

    *out = sign * result;
    return 0;
}
```