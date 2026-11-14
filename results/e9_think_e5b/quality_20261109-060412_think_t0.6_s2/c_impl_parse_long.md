<think>
Okay, I need to write a C function called parse_long that takes a string and returns 0 on success, -1 on error. The function should parse a decimal integer, optional leading + or -, followed by one or more digits. No spaces, the whole string must be consumed. And I can't use strtol or similar functions. Let's think about how to approach this.

First, I need to check the input string. Let's start by checking if the string is NULL or empty. If it's NULL, return -1. If it's empty, also return -1.

Then, check the first character. It can be '+' or '-', or a digit. So, if the first character is '+' or '-', then we'll note the sign and move to the next character. But if it's a digit, then we proceed. However, if it's neither, then it's invalid.

Once the sign is handled, we need to process the digits. We need to make sure that there's at least one digit. So, after the optional sign, there must be at least one digit. Otherwise, it's invalid.

So, the steps are:

1. Check for NULL or empty string. Return -1 if so.
2. Check the first character for sign.
3. Then process each subsequent character as a digit.
4. While processing digits, accumulate the value into a long.
5. If at any point a non-digit is found, return -1.
6. After processing all digits, check if the entire string was consumed.
7. Also, check if the value is within the range of long. If not, return -1.

But how to handle the value? Let's think. For each digit, we can multiply the current value by 10 and add the new digit. But since the value can be negative, we need to handle that.

Wait, but the sign is handled first. So, for example, if the string starts with '-', then the sign is -1, and the rest of the digits are processed as positive. Then the final value is sign * value.

So, here's the plan:

Initialize a variable 'sign' as 1. If the first character is '-', set sign to -1. Then, process the digits.

Now, for the digits: we need to loop through each character. For each character, check if it's a digit. If not, return -1. Otherwise, convert it to a numeric value (like c - '0').

But we also need to accumulate the value. Let's say we have a variable 'value' that starts at 0. For each digit, value = value * 10 + digit. But since the value can be up to the maximum of a long, we need to check for overflow.

Wait, but how to check for overflow? For example, if the value exceeds LONG_MAX, then it's an error. So, during processing each digit, we need to check if adding the next digit would cause overflow.

But how to do that without using strtol? Let's think. For each digit, we can check if the current value is greater than LONG_MAX / 10. If so, then multiplying by 10 would exceed, so adding the digit would overflow. Similarly for negative numbers, but since we handle the sign first, maybe we can check for positive values.

Wait, the sign is already handled. So during processing digits, the value is positive. So, if the value is greater than LONG_MAX / 10, then adding another digit (which is at least 0) would make it overflow. So, for example, if the current value is (LONG_MAX / 10) and the next digit is 5, then value * 10 + 5 would be (LONG_MAX) + 5, which is over. So, we need to check for that.

So, during processing each digit:

current_value = current_value * 10 + (digit_value)

But before that, check if current_value > LONG_MAX / 10. If yes, then overflow. Also, if current_value == LONG_MAX / 10, then check if the next digit is more than 9 (but since digits are 0-9, that's not possible. Wait, if current_value is LONG_MAX / 10, then multiplying by 10 would be LONG_MAX. Then adding the digit (which is 0-9) would be up to LONG_MAX + 9. Which is over. So, if the current value is LONG_MAX / 10, and the next digit is 9, then the total would be LONG_MAX + 9, which is over. So, in that case, we need to return -1.

So, the steps are:

Initialize value to 0. For each digit in the string (after the sign):

Check if value > LONG_MAX / 10. If yes, overflow.

Else, check if value == LONG_MAX / 10 and the next digit is greater than 9. If yes, overflow.

If any of these, return -1.

Else, value = value * 10 + digit.

So, we need to have the constants for LONG_MAX. But in C, the headers include limits.h, which defines LONG_MAX. So, we can use that.

So, the steps for the code:

First, check if s is NULL or empty. If so, return -1.

Then, check the first character. If it's '+' or '-', then set sign and move to next character. Otherwise, start processing digits.

Then, process each character as a digit. For each step, check if the character is a digit. If not, return -1.

Also, during processing, check for overflow.

Once all digits are processed, check that the entire string was consumed. For example, if after processing the sign and digits, the index is at the end of the string.

So, let's think about the code structure.

We need to track the current position in the string. Let's have a variable i, starting at 0.

First, check if s is NULL. Then, check if the length is 0. If so, return -1.

Then, check the first character. If it's '+' or '-', then i increments by 1. Then, check if there are any digits left. If not, return -1 (since there's no digits after sign).

Then, process each digit. For each character in s[i], check if it's a digit. If not, return -1. Then, compute the value.

But how to track the current position? Let's think:

Initialize i = 0.

if (s[i] == '+' || s[i] == '-') {
    sign = s[i] == '-' ? -1 : 1;
    i++;
} else {
    sign = 1;
}

Then, check if i is at the end of the string. If yes, then return -1 (no digits). Because the string is like "+" or "-" but no digits.

Then, process digits:

value = 0;

while (i < len) {
    char c = s[i];
    if (c < '0' || c > '9') {
        return -1;
    }
    int digit = c - '0';
    // check overflow
    if (value > LONG_MAX / 10) {
        return -1;
    }
    if (value == LONG_MAX / 10 && digit > 9) {
        return -1;
    }
    value = value * 10 + digit;
    i++;
}

After processing all digits, check if i is at the end of the string. If not, then there are characters left, which is invalid. So return -1.

Wait, but the code needs to check that the entire string is consumed. So, after processing the digits, the i must be equal to the length of the string.

So, the code steps:

Check that after processing the sign and digits, i is at the end of the string.

So, the code:

len = strlen(s);

if (i == len) {
    return -1; // no digits after sign
}

Then, process the digits.

Wait, but after the sign, there must be at least one digit. So, after the sign, if i is at len, then return -1.

So, the code:

After handling the sign, check if i is at len. If yes, return -1.

Then, process digits.

Once all digits are processed, check if i is at len. If not, return -1.

So, putting it all together:

In code:

#include <limits.h>
#include <string.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    size_t len = strlen(s);
    if (len == 0) return -1;

    int sign = 1;
    size_t i = 0;

    if (s[i] == '+' || s[i] == '-') {
        sign = (s[i] == '-') ? -1 : 1;
        i++;
    }

    // After sign, there must be at least one digit
    if (i >= len) {
        return -1;
    }

    long value = 0;
    while (i < len) {
        char c = s[i];
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';

        // Check for overflow
        if (value > LONG_MAX / 10) {
            return -1;
        }
        if (value == LONG_MAX / 10 && digit > 9) {
            return -1;
        }
        value = value * 10 + digit;
        i++;
    }

    // Check if the entire string is consumed
    if (i != len) {
        return -1;
    }

    *out = (long)(sign * value);
    return 0;
}

Wait, but wait. What if the value is within the range of long? For example, if the value is 1234567890, but the long can hold that. But if the value is larger than LONG_MAX, then it's an error.

But in the code, during processing each digit, we check for overflow. So, for example, if the value is already LONG_MAX / 10, and the next digit is 9, then the value would be (LONG_MAX / 10)*10 + 9 = LONG_MAX + 9, which is over. So the code returns -1.

But what about the case when the value is exactly LONG_MAX? For example, if the string is "2147483647", then the code would process it correctly. Let's check:

LONG_MAX is 2^63 - 1, but for 32-bit long, it's 2^31 -1. Wait, but the code uses the actual LONG_MAX from the system. So, the code should handle that.

But in the code, after processing all digits, the value is multiplied by sign and stored in *out. So, that's correct.

But what about negative numbers? For example, if the value is -LONG_MAX? Let's see. The code handles the sign first. So, for example, if the string is "-2147483648", then sign is -1, and value is 2147483648. But if the long can hold that, then it's okay. But if the long is 32-bit, then 2147483648 is 2^31 which is larger than LONG_MAX (which is 2^31-1). So, in that case, the code would return -1.

So, the code handles that.

But wait, the code checks for overflow during processing. So, for example, if the value is 214748364 (which is 2^31-1 - 10?), then adding a digit 8 would make it 2147483648, which is over LONG_MAX (assuming 32-bit long). So, the code returns -1.

Yes. So, the code should handle that.

But what about the case where the string is "0"? Then, it's valid. The code would process it as value 0, and return 0.

Another case: the string is "123456789012345", which is longer than the max long. The code would check during processing and return -1.

So, the code seems to handle that.

Now, what about the case where the string is "12345678901234567890", which is way larger than LONG_MAX? The code would return -1.

Another edge case: the string is "0", which is valid. The code would process it.

Another edge case: the string is "+0", which is valid. The code would process it as 0.

Another case: the string is "-0", which is valid, and the code would return 0.

So, the code seems to handle that.

Now, what about the case where the string is "123abc"? The code would process the '1', '2', '3', then at 'a' it returns -1.

So, that's correct.

What about the string "123"? The code processes it, returns 0, and stores 123.

Now, what about the string "-123"? The code processes it as sign -1, value 123, so *out is -123.

But what about the case where the string is "-12345678901234567890"? It would be checked for overflow during processing.

So, the code seems correct.

Now, the headers needed: the code uses strlen, so include string.h. Also, limits.h for LONG_MAX. So, the code should include those.

Now, the function returns 0 on success, -1 on error. And leaves *out unchanged on error.

So, the code should be correct.

Wait, but in the code, after processing all digits, we check if i == len. So, for example, if the string is "123", then after processing, i is 3, which equals len (3). So it's okay.

But what if the string is "123a"? Then, during the loop, i is 3 (the 'a'), which is not a digit, so returns -1.

Yes.

Another case: the string is "+123a". The code processes the '+' sign, then processes the 123, then checks for 'a' and returns -1.

So, all cases are handled.

So, the code seems to be correct.
</think>

```c
#include <limits.h>
#include <string.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    size_t len = strlen(s);
    if (len == 0) return -1;

    int sign = 1;
    size_t i = 0;

    if (s[i] == '+' || s[i] == '-') {
        sign = (s[i] == '-') ? -1 : 1;
        i++;
    }

    if (i >= len) return -1;

    long value = 0;
    while (i < len) {
        char c = s[i];
        if (c < '0' || c > '9') return -1;
        int digit = c - '0';

        if (value > LONG_MAX / 10) return -1;
        if (value == LONG_MAX / 10 && digit > 9) return -1;
        value = value * 10 + digit;
        i++;
    }

    if (i != len) return -1;

    *out = (long)(sign * value);
    return 0;
}
```