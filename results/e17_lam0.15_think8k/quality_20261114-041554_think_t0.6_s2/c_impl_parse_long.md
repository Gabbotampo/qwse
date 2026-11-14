<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and parses a decimal integer. The function should return 0 on success and -1 on error. Let me think about how to approach this without using strtol or similar functions.

First, I need to handle the optional '+' or '-'. So the first character could be a sign, then digits. The string must be entirely consumed, so after the digits, there should be nothing left.

Let me outline the steps:

1. Check if the input string is NULL. If so, return -1.
2. Check if the string is empty. If yes, return -1.
3. Check the first character for a sign. If it's '+' or '-', then we note the sign and move to the next character. If it's not a digit and not a sign, then it's invalid.
4. Then, we need to parse the digits. Each character must be a digit. We can loop through each character, checking if it's between '0' and '9'.
5. While parsing digits, we can build the number. But since long can be up to 2^63-1 (assuming 64-bit), we need to check for overflow.

Wait, how to handle overflow? Let's think. For each digit, we can multiply the current value by 10 and add the digit. But if at any point the value exceeds LONG_MAX, we return -1.

But how do I check for overflow during the parsing?

Let me think. Let's assume that the maximum value for a long is defined as LONG_MAX. Similarly, the minimum is LONG_MIN. So during parsing, if the current value is greater than LONG_MAX / 10, then adding the next digit would overflow. Similarly for negative numbers.

But since we have a sign, maybe we should handle positive and negative cases separately.

Let me outline the steps again:

- Check for NULL or empty string.
- Check sign.
- Parse digits, checking each character is a digit.
- While parsing, build the value as a long.
- Check if the value exceeds LONG_MAX or is less than LONG_MIN (if negative).
- If all good, set *out to the value and return 0. Else, return -1.

But how to handle the sign? Let's say we have a sign variable, say sign = 1 for positive, -1 for negative. Then, after parsing the digits, multiply by sign.

But during parsing, if the number is too big, even after applying the sign, it might overflow.

For example, if the number is "123456789012345", and the sign is positive, but that's larger than LONG_MAX, then it's an error.

So during the digit parsing, we need to check for overflow.

Let me think about the steps for parsing digits:

Initialize value to 0.

For each character in the string (after the optional sign):

- Check if it's a digit. If not, return error.
- Convert the character to a digit (c - '0').
- Multiply current value by 10 and add the digit.
- Check if this new value exceeds LONG_MAX. But how?

Wait, the maximum value for a long is LONG_MAX. So, during the process, if the current value is greater than LONG_MAX / 10, then multiplying by 10 would exceed LONG_MAX. So, for example, if the current value is LONG_MAX / 10, then adding a digit would be okay, but if it's more than that, then adding another digit would overflow.

So, during each step, after multiplying by 10 and adding the digit, check if the value is greater than LONG_MAX or less than LONG_MIN (if negative).

Wait, but for negative numbers, the sign is applied after parsing the digits. So, for example, if the sign is negative, then the value is -value. So, during the digit parsing, we need to check if the value exceeds LONG_MAX / 10, and then after applying the sign, check if it's less than LONG_MIN.

But perhaps it's easier to handle the sign first, then parse the digits as positive, then apply the sign.

So here's a plan:

- Check for sign. If sign is '-', then we'll multiply by -1 at the end. But during parsing, we can check if the digits form a number that, when multiplied by the sign, is within the range.

But during the parsing of digits, we can check if the digits form a number that is in the range [0, LONG_MAX] if positive, or [0, LONG_MAX] if negative (since multiplying by -1 would make it go to -LONG_MAX, etc).

So, let's say we parse the digits as a positive number. Then, after that, we check if the sign is negative. So, the value after parsing digits is positive. Then, if sign is negative, we multiply by -1. Then check if the final value is within LONG_MIN and LONG_MAX.

But during the parsing of digits, we need to check that the digits form a number that, when multiplied by the sign, doesn't overflow.

So, for example, if the sign is negative, and the digits form a number that is greater than LONG_MAX, then multiplying by -1 would be -LONG_MAX, but if the digits are larger than LONG_MAX, then even with the sign, it would be out of range.

So, during digit parsing, we can check that the value is <= LONG_MAX / 10 (for positive sign) or <= LONG_MAX (if the sign is negative and the digits are such that when multiplied by -1, it's within the range).

This might be a bit tricky. Let me think of an example.

Suppose the sign is negative. The digits are "2147483648". Then the parsed value is 2147483648. Then, applying the sign, it becomes -2147483648. Which is within LONG_MIN (assuming long is 32-bit). But if the digits are "2147483649", then applying the sign would be -2147483649, which is less than LONG_MIN (assuming LONG_MIN is -2147483648 for 32-bit). So that would be an error.

So during parsing, when the sign is negative, the digits must form a number that is <= LONG_MAX (since when multiplied by -1, it's >= LONG_MIN).

But during the parsing of the digits, we need to check that the digits form a number that is <= LONG_MAX (for positive sign) or <= LONG_MAX (for negative sign) as well.

Wait, for the negative case, the digits must be <= LONG_MAX (since the final value would be -digits, which must be >= LONG_MIN, i.e., digits <= -LONG_MIN. But if LONG_MIN is -2^31, then digits can be up to 2^31-1, which is 2147483647. So if the digits are 2147483648, then -digits would be -2147483648, which is LONG_MIN. So that's okay. But if digits are 2147483649, then -digits would be -2147483649, which is less than LONG_MIN (assuming 32-bit long). So that's an error.

So during parsing, when the sign is negative, the digits must be <= LONG_MAX. Because the maximum value for the digits is LONG_MAX, and when multiplied by -1, it becomes -LONG_MAX, which is the minimum value.

So, during the parsing of digits, regardless of the sign, the digits must form a number that is between 0 and LONG_MAX.

So, the steps for parsing digits:

Initialize value to 0.

For each character in the digits part:

- Check if it's a digit. If not, return error.
- Convert to digit (c - '0').
- Check if value > LONG_MAX / 10. If yes, then multiplying by 10 would exceed LONG_MAX. So return error.
- Multiply value by 10 and add the digit.
- Check if value > LONG_MAX. If yes, return error.

Wait, but after multiplying by 10 and adding the digit, we need to check if it's beyond LONG_MAX. So for example, if the current value is 214748364, and we add a digit 8, then 214748364 * 10 + 8 = 2147483648. If LONG_MAX is 2147483647, then that's an overflow.

So during each step, after multiplying by 10 and adding the digit, check if value exceeds LONG_MAX.

But how to handle this during the loop?

Let me think. For each digit, we can check:

If the current value is greater than LONG_MAX / 10, then multiplying by 10 would exceed LONG_MAX. So we can check that first. For example, if the current value is 214748364 (assuming LONG_MAX is 2147483647), then 214748364 * 10 = 2147483640, which is less than LONG_MAX. Then adding the digit (say 8) would be 2147483648, which is larger than LONG_MAX. So in that case, we need to check after multiplying by 10 and adding the digit.

So the steps are:

value = 0

for each digit in the digits:

   if value > LONG_MAX / 10:

       return -1

   value = value * 10 + (digit)

   if value > LONG_MAX:

       return -1

But wait, for example, if value is 1, and the next digit is 9, then 1*10 +9=19. If LONG_MAX is 10, then 19 is larger than LONG_MAX, so we return error.

But if we check value > LONG_MAX / 10 first, then for value=1, LONG_MAX /10 is 1 (if LONG_MAX is 10). So 1 is not greater than 1, so proceed. Then value becomes 19, which is greater than 10, so return error.

But if we check after multiplying, that's correct.

So that's the way to handle it.

But what if the value is exactly LONG_MAX / 10, then multiplying by 10 would be LONG_MAX, then adding a digit would be LONG_MAX + digit. So if the digit is 0, it's okay. If the digit is 1, then it's over.

So the check for value > LONG_MAX / 10 ensures that multiplying by 10 won't overflow, but then after adding the digit, we need to check again.

So the code for parsing digits would be:

long value = 0;

for (int i = start; i < len; i++) {

    char c = s[i];

    if (c < '0' || c > '9') return -1;

    long digit = c - '0';

    if (value > LONG_MAX / 10) return -1;

    value = value * 10 + digit;

    if (value > LONG_MAX) return -1;

}

But wait, what if the value is exactly LONG_MAX / 10? Then multiplying by 10 gives exactly LONG_MAX, and adding a digit (say 0) would be okay. But if the digit is 1, then value would be LONG_MAX + 1, which is over.

So the code seems correct.

Now, putting it all together.

First, check if s is NULL. If so, return -1.

Then, check if the string is empty (length 0). Return -1.

Then, check the first character for sign.

Let me think about the code structure.

We can loop through the string.

Let me write the code step by step.

First, include headers: we need stdlib.h for LONG_MAX, but wait, in C, the headers for long are in limits.h. Or maybe in stdlib.h? Let me check.

In C, the limits for integer types are defined in <limits.h>. So we need to include that.

So, the headers needed are <limits.h> and <string.h> for string functions.

Wait, for checking the length of the string, we can use strlen, so we need string.h.

So the code would include:

#include <limits.h>

#include <string.h>

But the problem says to include the headers needed and not write a main function.

So the function parse_long:

int parse_long(const char *s, long *out) {

    // Check for NULL

    if (s == NULL) {

        return -1;

    }

    // Check for empty string

    if (strlen(s) == 0) {

        return -1;

    }

    // Check for sign

    int sign = 1;

    if (s[0] == '-') {

        sign = -1;

        // move to next character

        s++;

    } else if (s[0] == '+') {

        s++;

    }

    // Now, parse digits

    long value = 0;

    int len = strlen(s);

    for (int i = 0; i < len; i++) {

        char c = s[i];

        if (c < '0' || c > '9') {

            return -1;

        }

        long digit = c - '0';

        if (value > LONG_MAX / 10) {

            return -1;

        }

        value = value * 10 + digit;

        if (value > LONG_MAX) {

            return -1;

        }

    }

    // After parsing all digits, apply sign

    long result = value * sign;

    // Check if the result is within range?

    // Wait, because the value was parsed as a positive number, and the sign is applied.

    // For example, if the sign is -1, and value is 2147483648, then result is -2147483648, which is LONG_MIN if long is 32-bit.

    // But the value was parsed as 2147483648, which is larger than LONG_MAX (assuming LONG_MAX is 2147483647), so that would have been caught in the loop.

    // So in this case, the value is already within the range of 0 to LONG_MAX. So when multiplied by sign, it's between -LONG_MAX and LONG_MAX.

    // So no need to check again here?

    // Wait, suppose the sign is -1, and the parsed value is 0. Then result is 0, which is okay.

    // But what if the parsed value is 1, and sign is -1, then result is -1, which is within range.

    // So the check during the parsing of digits ensures that the value is between 0 and LONG_MAX. Then, applying the sign, the result is between -LONG_MAX and LONG_MAX.

    // So no need to check again here.

    // So set out to result.

    *out = result;

    return 0;

}

Wait, but what if the string is "0"? Then it's okay.

But what about the case where the digits are 0, and the sign is negative? Like "-0". According to the problem statement, the function should parse it as 0. So that's correct.

But what if the string is "0123"? That's allowed? The problem says "one or more digits", so leading zeros are allowed. So "0123" is okay, and it's parsed as 123.

But wait, the problem says "decimal integer: an optional leading '+' or '-' followed by one or more digits". So leading zeros are allowed.

But the code above parses "0123" as 123, which is correct.

But what about the case where the digits are "0" and the sign is positive? Then value is 0, which is okay.

Now, what about the case where the entire string is parsed, but the digits are more than LONG_MAX?

For example, if the string is "12345678901234567890", which is a very large number. The code would check during each iteration.

But let's say that LONG_MAX is 2147483647 (for 32-bit long). Then, the code would correctly detect that the number is larger than LONG_MAX and return -1.

Now, what about the case where the string is "1234567890123456789" (which is 19 digits). Let's assume that the long is 64-bit, so LONG_MAX is 9223372036854775807. Then, the code would parse it correctly.

But the code uses LONG_MAX, which is defined in <limits.h>.

So the code seems to handle all cases.

But wait, what about the case where the string is "12345678901234567890", and after parsing, the value is 12345678901234567890, which is larger than LONG_MAX (say 2147483647). Then during the loop, the code would check if value > LONG_MAX / 10, and if so, return -1.

So that's correct.

Now, what about the case where the string is empty? The code checks for that.

But what if the string is just a sign? Like "-". Then, after the sign, the digits part is empty, so the loop runs for i=0 to len-1, which is 0. So the loop doesn't run. Then value is 0. Then result is 0 * sign, which is 0. But the problem says that the string must be consumed. So in this case, the string is "-". The digits part is empty. So the code would parse it as 0, but according to the problem, it should be an error because there are no digits.

So the code needs to check that after the sign, there is at least one digit.

Ah, that's a mistake in the code. The code currently checks for empty string, but if the string is just a sign, then the code would proceed to parse the digits part (which is empty). So the loop would not run, and value is 0. Then the result is 0 * sign, which is 0. But the problem says that the string must be consumed, so the entire string must be parsed. So if the string is just a sign, it's invalid because there are no digits.

So the code needs to check that after the sign, there is at least one digit.

So in the code, after handling the sign, we need to check that the remaining string is not empty.

So let's adjust the code.

After checking for empty string, we can check the sign, then check if the remaining string is empty.

So:

After handling the sign, the code should check if the remaining string is empty. For example, if the original string was "+", then after handling the sign, s is pointing to the end of the string (since s was incremented). So the length of the remaining string is 0. So we need to check that.

So in the code:

After handling the sign, check if the remaining string (s) is empty. Because the digits part must have at least one digit.

So:

After the sign handling:

if (s is now pointing to the end of the string, i.e., the original string was just a sign, then return -1.

But how to check that?

After handling the sign, we can check if the length of the remaining string is zero.

In code:

After handling the sign:

int len = strlen(s);

if (len == 0) { // after handling sign, the remaining string is empty

    return -1;

}

So in the code:

// Check for sign

int sign = 1;

if (s[0] == '-') {

    sign = -1;

    s++;

} else if (s[0] == '+') {

    s++;

}

// Now, check if the remaining string is empty.

if (strlen(s) == 0) {

    return -1;

}

// Then parse the digits.

So that would handle cases where the string is just a sign.

So the code now checks that after the sign, there is at least one digit.

So the code would now return -1 for strings like "+", "-", etc.

Now, let's think about the case where the string is "0". Then, after handling the sign (no sign), s is the same. Then, len is 1, so it proceeds. The loop runs once, parsing '0', value becomes 0. Then result is 0 * 1 = 0, which is correct.

Another case: "123" is parsed as 123.

Another case: "-123" is parsed as -123.

Another case: "+123" is parsed as 123.

What about "000123"? It's parsed as 123. Correct.

What about "123a"? The code would check each character. The 'a' is not a digit, so returns -1.

What about "12345678901234567890" (assuming it's within long's range)? It's parsed correctly.

Now, what about the case where the digits are exactly LONG_MAX?

For example, if LONG_MAX is 2147483647, and the string is "2147483647", then the code would parse it correctly.

But if the string is "2147483648", then during the loop, when processing the '8', value would be 214748364 * 10 + 8 = 2147483648, which is greater than LONG_MAX (2147483647), so returns -1.

So that's correct.

Now, what about the case where the digits are "2147483647" and the sign is '-'. Then, the value is 2147483647, multiplied by -1 gives -2147483647, which is LONG_MIN for 32-bit long. So that's correct.

Now, what about a string like "123456789012345678901234567890" which is way larger than LONG_MAX. The code would check during parsing and return -1.

Now, what about the case where the string is "12345678901234567890" and the long is 64-bit? Then, it would parse correctly.

So the code seems to handle all cases.

Now, the code needs to include the necessary headers. So the function would be:

#include <limits.h>

#include <string.h>

int parse_long(const char *s, long *out) {

    if (s == NULL) {

        return -1;

    }

    if (strlen(s) == 0) {

        return -1;

    }

    int sign = 1;

    if (s[0] == '-') {

        sign = -1;

        s++;

    } else if (s[0] == '+') {

        s++;

    }

    if (strlen(s) == 0) {

        return -1;

    }

    long value = 0;

    int len = strlen(s);

    for (int i = 0; i < len; i++) {

        char c = s[i];

        if (c < '0' || c > '9') {

            return -1;

        }

        long digit = c - '0';

        if (value > LONG_MAX / 10) {

            return -1;

        }

        value = value * 10 + digit;

        if (value > LONG_MAX) {

            return -1;

        }

    }

    *out = value * sign;

    return 0;

}

Wait, but what about the case where the string is "0"? The code would process it correctly.

Another test case: "12345678901234567890" (with a long that can handle it).

Another case: "123456789012345678901" (if it's larger than LONG_MAX, returns -1).

Now, the code uses strlen multiple times. That's okay, but for efficiency, we could calculate the length once. But since the problem doesn't specify efficiency, it's acceptable.

But in the code, after handling the sign, we check if the remaining string is empty. Then, in the loop, we use strlen(s) again. So in the loop, len is the length of the remaining string. But the loop runs for i from 0 to len-1. So that's correct.

But in the code, the variable len is set to strlen(s) after handling the sign. Then, the loop runs for i from 0 to len-1. So that's correct.

Another thing: in the code, after handling the sign, the code checks if the remaining string is empty. So, for example, if the original string is "+", then after handling the sign, s points to the end of the string (since s was incremented). Then, strlen(s) is 0, so returns -1.

But what if the original string is "-0"? Then, after handling the sign, s points to '0', which is not empty. Then, the loop runs once, parsing '0', value is 0. Then result is 0 * -1 = 0. Which is correct.

So the code seems correct.

Now, what about the case where the string is "12345678901234567890123456789012345678901234567890" (very long string) and the value exceeds LONG_MAX. The code would correctly return -1.

Now, what about the case where the string is "12345678901234567890" and the long is 64-bit. Then, it's parsed correctly.

So the code seems to handle all cases.

Now, the code uses the variable len as the length of the remaining string after the sign. But in the loop, it's using i from 0 to len-1. So that's correct.

Another thing: the code uses 'long' and 'LONG_MAX'. So the code is correct for 32-bit or 64-bit long.

Now, the code returns -1 on error, and sets *out to the parsed value only on success.

So the code is correct.

Now, the headers needed are <limits.h> for LONG_MAX and <string.h> for strlen.

So the complete code is:

#include <limits.h>

#include <string.h>

int parse_long(const char *s, long *out) {

    if (s == NULL) {

        return -1;

    }

    if (strlen(s) == 0) {

        return -1;

    }

    int sign = 1;

    if (s[0] == '-') {

        sign = -1;

        s++;

    } else if (s[0] == '+') {

        s++;

    }

    if (strlen(s) == 0) {

        return -1;

    }

    long value = 0;

    int len = strlen(s);

    for (int i = 0; i < len; i++) {

        char c = s[i];

        if (c < '0' || c > '9') {

            return -1;

        }

        long digit = c - '0';

        if (value > LONG_MAX / 10) {

            return -1;

        }

        value = value * 10 + digit;

        if (value > LONG_MAX) {

            return -1;

        }

    }

    *out = value * sign;

    return 0;

}

But wait, what about the case where the string is "0"?

It would parse correctly.

Another case: "123" returns 123.

Another case: "-123" returns -123.

Another case: "+123" returns 123.

Another case: "0123" returns 123.

Another case: "123a" returns -1.

Another case: "12345678901234567890" (assuming it's within long's range) returns the value.

Now, what about the case where the value is exactly LONG_MAX?

For example, if LONG_MAX is 2147483647, and the string is "2147483647", then it's parsed correctly.

But if the string is "2147483648", then during the loop, when processing the '8', value is 214748364 * 10 + 8 = 2147483648, which is greater than LONG_MAX (2147483647), so returns -1.

So that's correct.

Now, what about the case where the value is 0, and the sign is negative? Like "-0", which is parsed as 0. Which is correct.

So the code seems to handle all cases.

Thus, this should be the correct implementation.
</think>

```c
#include <limits.h>
#include <string.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) {
        return -1;
    }
    if (strlen(s) == 0) {
        return -1;
    }
    int sign = 1;
    if (s[0] == '-') {
        sign = -1;
        s++;
    } else if (s[0] == '+') {
        s++;
    }
    if (strlen(s) == 0) {
        return -1;
    }
    long value = 0;
    int len = strlen(s);
    for (int i = 0; i < len; i++) {
        char c = s[i];
        if (c < '0' || c > '9') {
            return -1;
        }
        long digit = c - '0';
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + digit;
        if (value > LONG_MAX) {
            return -1;
        }
    }
    *out = value * sign;
    return 0;
}
```