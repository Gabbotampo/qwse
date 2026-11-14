<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and returns 0 on success, -1 on error. The function should parse a decimal integer with optional leading + or -, followed by one or more digits. No spaces, the whole string must be consumed. And I can't use strtol, strtoll, etc. So I have to do it manually.

First, I need to check for the optional sign. So the first character could be '+' or '-'. Then, there must be at least one digit. So the string can't be empty. Also, the entire string must be consumed, so after parsing the digits, there should be no more characters left.

So the steps are:

1. Check if the string is NULL or empty. If so, return -1.
2. Check the first character for sign. If it's '+' or '-', then we note that and move to the next character. If it's neither, then we proceed without a sign.
3. Then, we need to parse one or more digits. So loop through each character, checking if it's a digit. If any non-digit is found, return -1.
4. Also, need to check if the value is within the range of long. So for each digit, we need to build the number and check for overflow.

Wait, how to handle the range? The long type can be 32-bit or 64-bit, but in C, it's platform-dependent. But the problem says to check if the value is outside the range of long. So I need to handle that.

But how to compute the value step by step and check for overflow. Let's think. For example, for a positive number:

Start with 0. For each digit, multiply current value by 10 and add the digit. But if during this process, the value exceeds LONG_MAX, then it's an error.

Similarly for negative numbers: same process, but multiply by -1 at the end.

But how to handle the sign. Let's think:

Initialize value as 0. Then, for each digit, value = value * 10 + (digit). But if the sign is negative, after processing all digits, multiply by -1.

So the steps:

Check if the string is NULL or empty. Return -1.

Check the first character. If it's '+' or '-', then sign is positive or negative. Then, process the rest of the string as digits. If the first character is not a sign, then sign is positive.

Then, for the digits: loop through each character. For each, check if it's a digit. If not, return -1. Also, during the loop, build the value and check for overflow.

So, for example, for each digit in the string:

digit = c - '0'

value = value * 10 + digit

But if value exceeds LONG_MAX, then return -1.

But how to check for overflow? Let's think. For example, if the sign is positive, then during processing, if value exceeds LONG_MAX, it's an error. Similarly for negative: if the value exceeds LONG_MAX in absolute terms, then it's an error.

Wait, but the sign is applied after processing the digits. So for example, if the sign is negative, then the value is - (value). So during processing, the value is computed as positive, then multiplied by -1.

So during processing, the value is built as a positive number, and then multiplied by the sign.

So the steps:

Check sign, then process digits. For each digit, check if it's a digit. Then, build the value. Then check if the value is within the range of long (positive or negative).

But how to handle the overflow. Let's think about the maximum value for a long. Let's assume that the long is 32 bits, which is common. So LONG_MAX is 2^31 - 1 = 2147483647. But if the long is 64 bits, then it's larger. However, the problem says to check if the value is outside the range of long. So we need to check if the value is beyond the maximum or minimum of long.

But since the function is supposed to return -1 if the value is outside the range, we need to compute the value step by step and check for overflow.

So, for example, during processing digits:

If the sign is positive, then after processing all digits, the value must be <= LONG_MAX. If it's negative, then after processing, the value must be >= LONG_MIN.

So for the processing:

Initialize value to 0.

For each character in the digits part:

digit = c - '0'

if (value > LONG_MAX / 10) then overflow.

if (value == LONG_MAX / 10 and digit > 9) then overflow.

Similarly for the negative case.

Wait, but the sign is handled after processing the digits. So during processing, the value is positive. Then, after processing, if the sign is negative, we check if the value is larger than LONG_MAX, then multiply by -1 and check if it's less than LONG_MIN.

So the algorithm:

Check if the string is NULL or empty. Return -1.

Check the first character for sign. Then, process the rest as digits. If there are no digits after the sign, return -1.

So for example, the string could be "-123", which is valid. But "123" is also valid. "12a" is invalid.

So, let's outline the code.

Function parse_long:

Parameters: const char *s, long *out.

First, check if s is NULL. If so, return -1.

Then check if the string is empty (s[0] is '\0'), return -1.

Then, check the first character. Let's see:

sign = 1;

if (s[0] == '-') {
    sign = -1;
    start = 1;
} else if (s[0] == '+') {
    start = 1;
} else {
    start = 0;
}

Then, we need to process the digits starting from start. So, the loop starts at start, and we need to process all characters until the end of the string.

But we also need to make sure that there's at least one digit. So, after the sign, there must be at least one digit. So, if the string is "+", then it's invalid.

So, after checking the sign, we need to check that there are digits left.

So, after the sign, the rest of the string must be digits. So, for example:

if (start is 0, then we have to process the digits starting at s[0], but we need to make sure that there is at least one digit.

So, let's proceed:

Initialize value to 0.

Then, loop through each character from start to end of string:

for (i = start; s[i] != '\0'; i++) {

    if (s[i] < '0' || s[i] > '9') {
        return -1;
    }

    digit = s[i] - '0';

    // check for overflow

    if (value > LONG_MAX / 10) {
        return -1;
    }

    if (value == LONG_MAX / 10 && digit > 9) {
        return -,1;
    }

    value = value * 10 + digit;

}

After processing all digits, check that the entire string is consumed. Wait, because the loop is from start to the end of the string. So, the loop runs until s[i] is '\0'. So, after processing, we need to make sure that there are no more characters left. Wait, but the loop is processing all characters starting from start. So, for example, the loop processes the digits, and if there are any characters after the digits, then the loop would have processed them. So, for example, if the string is "123abc", then the loop would process '1', '2', '3', then i would be 3, s[i] is 'a', which is not a digit, so the function returns -1.

Wait, but the loop is for (i = start; s[i] != '\0'; i++) { ... }, so the loop continues until s[i] is '\0'. So, during the loop, we check if the current character is a digit. If not, return -1. So, for example, if the string is "123abc", then during processing, when i is 3, s[i] is 'a', which is not a digit, so return -1. So, the code would correctly return -1.

But also, after processing all digits, we need to make sure that the entire string is consumed. For example, if the string is "123", then the loop runs for i=0, s[i] is '1', then i=1, s[i] is '2', then i=2, s[i] is '3', then i=3, s[i] is '\0', so loop ends. So the code is correct.

So, the code for the digits processing is:

value = 0;

for (i = start; s[i] != '\0'; i++) {

    if (s[i] < '0' || s[i] > '9') {
        return -1;
    }

    digit = s[i] - '0';

    // check overflow

    if (value > LONG_MAX / 10) {
        return -1;
    }

    if (value == LONG_MAX / 10 && digit > 9) {
        return -1;
    }

    value = value * 10 + digit;

}

But wait, what if the value is negative? Well, the sign is handled after this. So the value is built as a positive number. Then, multiply by sign.

Wait, but the code for overflow is for the case of positive numbers. For example, if the sign is negative, then the value after processing digits would be positive. Then, when multiplied by -1, it's negative. So, the overflow check is for the value as a positive number. So, the code for the overflow check is correct.

But what if the value is negative? Well, in this code, the value is built as a positive number. So, the overflow check is for the maximum positive value.

So, after processing all digits, the value is the absolute value of the number. Then, multiply by sign.

But then, we need to check if the value is within the range of long. For example, if the sign is positive, then the value must be <= LONG_MAX. If the sign is negative, then the value must be <= LONG_MAX (since when multiplied by -1, it becomes >= -LONG_MAX).

So, after the loop, we check if the value is within the range.

Wait, but during processing, the code already checks for overflow. Because during the loop, the code checks whether adding the next digit would cause the value to exceed LONG_MAX. So, for example, if the value is already LONG_MAX / 10, and the next digit is 9, then value * 10 + 9 would be LONG_MAX. So that's okay. But if the next digit is more than 9, then it's an overflow.

But what about when the sign is negative? For example, if the value is 2147483648 (which is 2^31), then multiplying by -1 would give -2147483648, which is within the range of long if long is 32 bits. Wait, but LONG_MAX is 2^31 -1. So, 2147483648 is larger than LONG_MAX. So, if the value is 2147483648, then with sign negative, it would be -2147483648, which is less than LONG_MIN (assuming LONG_MIN is -2^31). Wait, no. If long is 32 bits, then LONG_MIN is -2147483648. So, if the value is 2147483648, then with sign negative, it's -2147483648, which is exactly LONG_MIN. So that's okay.

But if the value is 2147483649, then with sign negative, it would be -2147483649, which is less than LONG_MIN. So that's an error.

So, during processing, the code checks for overflow in the positive direction. But when the sign is negative, the value is multiplied by -1. So, the code needs to check that the value after multiplying by sign is within the range.

Wait, but during the processing of digits, the code checks for overflow in the positive direction. So, if the value is LONG_MAX, then with sign positive, it's okay. But if the sign is negative, then the value becomes -LONG_MAX, which is within the range of long (assuming that long is 32 bits).

But what if the value is larger than LONG_MAX? For example, if the value is 2147483648, then with sign positive, it's over. But with sign negative, it's -2147483648, which is within the range of long if long is 32 bits.

So, the code during the processing of digits checks for overflow when the sign is positive. But for the sign negative, the code may have a value that's larger than LONG_MAX, but when multiplied by -1, it's within the range of long. So, how to handle that?

Wait, the code during the processing of digits checks for overflow in the positive direction. So, for example, if the value is 2147483648, then during processing, the code would have detected that as an overflow (since 2147483648 is larger than LONG_MAX). So, the code returns -1. So, the code for checking overflow is correct.

Wait, because during processing, the code checks whether the value exceeds LONG_MAX. So, even if the sign is negative, the code would have already checked for overflow in the positive direction. For example, if the value is 2147483648, then the code would have detected that as an overflow. So, the code would return -1. But if the sign is negative, then the value would be -2147483648, which is within the range of long. So, why does the code check for overflow in the positive direction?

Because the code builds the value as a positive number. So, for the sign negative, the value is built as a positive number, then multiplied by -1. So, the code during processing digits checks that the value is within the positive range. But for the sign negative, the value after multiplying by -1 could be within the long range. So, the code is correct.

Wait, but if the value is 2147483648, then the code would have returned -1. Because during processing, the value is built as 2147483648, which is larger than LONG_MAX (assuming that LONG_MAX is 2147483647). So, that's correct. So, the code would return -1 for that case.

So, the code is correct.

So, after processing the digits, the code has the value as a positive number. Then, multiply by the sign. But the code already checked that the value is within the positive range. So, the sign is applied, and the result is within the long range.

Wait, but what if the value is 2147483647 (which is LONG_MAX) and the sign is positive. Then, it's okay. If the sign is negative, the value is -2147483647, which is within the range of long. So, that's okay.

So, the code is correct.

So, putting it all together:

Check for NULL string. Then check for empty string. Then check the sign. Then process the digits, checking for overflow. Then, after processing, multiply by sign and store in *out. Return 0.

But wait, the code for the digits processing needs to check that there is at least one digit. Because if the string is just "+" or "-", then the code would process zero digits, and the value is 0. Then, multiply by sign, which would be 0. But that's invalid, because the string must have one or more digits.

So, after processing the sign, the code must check that there are digits left. So, for example, if the string is "+", then start is 1, and the loop starts at i=1, which is s[1] is '\0', so the loop runs once. The loop checks for digits. But s[i] is '\0', which is not a digit. So returns -1. So that's correct.

But what if the string is "+" followed by digits? Like "+123".

So, the code would process the digits correctly.

So, the code for the digits processing is correct.

So, the code steps:

Check for s == NULL: return -1.

Check for empty string: return -1.

Check the sign.

Then, process the digits. So, after the sign, there must be at least one digit.

But the code for processing digits is in a loop that runs until s[i] is '\0'. So, for example, if the string is "+", then start is 1. The loop runs for i=1, s[i] is '\0', so the loop runs once. The code checks if s[i] is a digit. s[i] is '\0', which is not a digit. So returns -1. So that's correct.

So, the code is correct.

Now, the code for the function:

We need to include headers. The headers needed are stdio.h? Or stdlib.h? Well, the function is using long, which is in stdlib.h. Also, the function needs to return 0 or -1. So, the headers needed are stdlib.h, and stdio.h? Or maybe not. Wait, the function is using long, which is in stdlib.h. So, the code needs to include stdlib.h. Also, the function is using const char *s, which is in stdio.h. But perhaps the code needs to include stdio.h for the function's parameters. But the code can use the standard headers.

So, the code needs to include stdlib.h for long, and stdio.h for the function parameters. Or maybe not. The code can include stdlib.h and stdio.h.

So, the code:

#include <stdio.h>
#include <stdlib.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || s[0] == '\0') {
        return -1;
    }

    int sign = 1;
   