<think>
Okay, I need to write a C function called parse_long that takes a string and returns 0 on success, -1 on error. Let's think about how to approach this without using strtol or similar functions.

First, the function needs to check for an optional '+' or '-'. Then, one or more digits. The entire string must be consumed. So, the steps are:

1. Check if the string is null or empty. If so, return -1.
2. Check for a sign character. If present, note it and move to the next character.
3. Then, check that the rest of the string is all digits. Also, make sure there's at least one digit.
4. Convert the digits into a long integer. But need to handle overflow.
5. If any of these steps fail, return -1 and leave out unchanged.

So, let's break it down.

First, check if s is NULL. If yes, return -1. Also check if the string is empty. If yes, return -.

Then, check for the sign. So, the first character could be '+' or '-'. We can check that. Let's have a variable sign that is 1 for negative, 0 for positive. Then, increment the pointer after that.

Then, process the digits. For each character, check if it's a digit. Also, need to accumulate the digits into a number. But since long can be up to 2^63-1, we need to check for overflow.

Wait, the function needs to return -1 if the value is outside the range of long. So, we have to check that during conversion.

So, for example, if the string is "123456789012345", we need to check if that's within the long range.

So, how to convert the digits into a long?

Let's think: we can loop through each character, converting each digit to a value, and accumulating the number. But during accumulation, check if the value exceeds the maximum long.

Wait, but for positive numbers, the max is LONG_MAX. For negative numbers, the min is LONG_MIN.

So, let's handle the sign first. Then, process each digit, multiplying the current value by 10 and adding the digit. But during this process, check for overflow.

For example, if the current value is 100000000000000, and the next digit is 0, then 100000000000000 * 10 + 0 = 1000000000000000. But if the long is 32-bit, that's 2^31-1. So, need to check if the value is within the range.

So, during the digit processing, we need to check for overflow. Let's think about how to do that.

Let's say we have a variable value, initialized to 0. For each digit, we do value = value * 10 + digit. But before each multiplication, check if the value is such that multiplying by 10 would exceed LONG_MAX. For example, if the value is already LONG_MAX / 10, then adding a digit would cause overflow.

Wait, but how to check for overflow. For example, if the current value is 1000000000, and we add a digit 0, then 1000000000 * 10 + 0 = 10000000000. But if the long is 32-bit, that's 2^31-1 is 2147483647. So, if the value is more than that, it's overflow.

So, during processing, for each digit, we need to check if the current value is such that multiplying by 10 and adding the digit would exceed the long's range.

So, for example, during the loop:

if the current value is greater than LONG_MAX / 10, then multiplying by 10 would overflow. So, if the digit is greater than 0, then it's over. Similarly, for negative numbers, check if the current value is less than LONG_MIN / 10, etc.

But since the sign is handled before, maybe we can handle positive and negative cases separately.

So, let's outline the steps:

Check if s is NULL or empty. If so, return -1.

Check for sign. Then process digits.

Let me think about the code structure.

First, the function signature is:

int parse_long(const char *s, long *out);

We need to include headers. Probably, <stdlib.h> for LONG_MIN and LONG_MAX, and <ctype.h> for isdigit.

So, headers needed are:

#include <ctype.h>
#include <limits.h>

Now, the code:

First, check for s being NULL. Also check if the string is empty (length 0). If either, return -1.

Then, check for sign. So, if s[0] is '+' or '-', then set sign and move to next character. But need to check that the rest of the string is digits.

Then, process each character as digits, accumulating the value. Also check for overflow.

Let me think about code steps:

Initialize value to 0.

Check for sign. Let's have a variable sign = 1. If the first character is '-', then sign = -1.

Then, for each character in the string (after the sign), check if it is a digit. If not, return -1.

Also, need to make sure that there's at least one digit. So, if after the sign, there are no more characters, return -1.

So, for example, if the string is "-+", then after the '-', there's no digits. So return -1.

So, code steps:

Initialize index i to 0.

Check if s[0] is '+' or '-'. Then i is incremented, and sign is set.

Then, loop over the rest of the string, starting at i.

For each character:

- if it's not a digit, return -1.

- else, process the digit.

But during processing, check for overflow.

Let me think about how to accumulate the value.

For example, for each digit, we can do:

value = value * 10 + (digit - '0');

But during this, check if the value is beyond the range.

But how to check for overflow. For example, if the value is already greater than LONG_MAX / 10, then multiplying by 10 would exceed the maximum.

So, for positive numbers:

if (value > LONG_MAX / 10) {
    if (digit > 0) {
        overflow, return -1;
    }
}

Similarly, for negative numbers:

if (value < LONG_MIN / 10) {
    if (digit > 0) {
        underflow, return -1;
    }
}

Wait, but for negative numbers, the sign is already handled. So, when processing digits, the value is the absolute value. So, during processing, the sign is considered.

Wait, perhaps the code should process the digits as positive, then multiply by the sign at the end.

So, let's think:

After checking the sign, process the digits as a positive number. Then multiply by sign.

So, for example, if the sign is negative, then the value is multiplied by -1.

So, during the processing, the code accumulates the digits as positive.

So, for example, the code would:

value = 0;

for (i = start; i < len; i++) {
    char c = s[i];
    if (c < '0' || c > '9') {
        return -1;
    }
    int digit = c - '0';
    if (value > LONG_MAX / 10) {
        if (digit > 0) {
            return -1;
        }
    }
    value = value * 10 + digit;
}

So, after that, multiply by sign.

But how to check for overflow in this case.

So, during processing, for each digit, check if value * 10 + digit would overflow.

So, for example, if the current value is 214748364 (which is 2^31-1 - 7) and the next digit is 7, then 214748364 * 10 + 7 = 2147483647, which is 2^31-1. So that's okay.

But if the value is 2147483647, then multiplying by 10 would be 21474836470, which is larger than LONG_MAX (2147483647), so that's overflow.

So, the code would check whether value is greater than LONG_MAX / 10. If so, then adding a digit that's more than 0 would cause overflow.

So, in code:

if (value > LONG_MAX / 10) {
    if (digit > 0) {
        return -1;
    }
}

But if the digit is 0, then value * 10 + 0 is equal to value * 10, which could be up to LONG_MAX.

Wait, for example, if value is 214748364 (which is 2^31-1 - 7), then 214748364 * 10 is 2147483640. Adding 0 would be 2147483640, which is less than LONG_MAX. So, the code would accept that.

So, the check is that if the value is greater than LONG_MAX / 10, then adding any digit would cause overflow if the digit is positive.

So, for example, if the digit is 0, then it's okay.

So, during processing, we need to check for that.

So, the code would loop through each digit, and for each, check if adding it would cause overflow.

So, that's the way to handle overflow.

Once the digits are processed, then the value is multiplied by the sign.

So, the code would:

if (sign == -1) {
    value = -value;
}

But then, after that, check if the value is within the range of long. Because, for example, if the digits are 2147483648, then the value is 2147483648, which is larger than LONG_MAX (2147483647), so that's an error.

Wait, but during processing, the code would have checked for that.

Because, for example, when the value is 2147483647, the next digit is 8. Then, value is 2147483647, and 2147483647 * 10 is 21474836470, which is larger than LONG_MAX (2147483647). So, during processing, the code would check if value > LONG_MAX / 10. Since 2147483647 is larger than LONG_MAX / 10 (which is 214748364), then digit is 8, which is >0. So, returns -1.

So, the code would have already checked for overflow.

So, once the loop is done, the value is correct.

So, after processing all digits, the code can store the value in *out, and return 0.

Now, the steps:

Check for s being NULL or empty.

Then, check for sign.

Then, check that there is at least one digit.

Then, process digits.

Now, code steps:

First, check s is not NULL and length is not zero.

In code:

if (s == NULL || *s == '\0') {
    return -1;
}

Then, check for sign.

int sign = 1;
if (s[0] == '-') {
    sign = -1;
} else if (s[0] == '+') {
    // do nothing, sign remains 1
}

Then, increment i to 1.

Then, check that there is at least one digit. So, if after the sign, the string is empty, return -1.

So, for example, if the string is "+", then after the sign, there are no digits. So, return -1.

So, after checking the sign, we need to check that the rest of the string is not empty.

But how to check that? Well, after the sign, the rest of the string must be non-empty.

So, after the sign, the current index is i. Let's track the index.

Let me think of code:

int i = 0;

if (s[0] == '-' || s[0] == '+') {
    i++;
}

Then, check if i >= len. If yes, return -1.

So, len is the length of the string. So, in code:

size_t len = strlen(s);

if (len == 0) {
    return -1;
}

Then, after handling the sign, check if i is at the end of the string. If yes, return -1.

So, for example, if the string is "+", then after the sign, i is 1, which is the end of the string. So, return -1.

So, code:

if (i >= len) {
    return -1;
}

Then, process the digits.

So, the code needs to loop through the remaining characters.

So, let's have:

long value = 0;

for (i = start; i < len; i++) {
    char c = s[i];
    if (c < '0' || c > '9') {
        return -1;
    }
    int digit = c - '0';
    if (value > LONG_MAX / 10) {
        if (digit > 0) {
            return -1;
        }
    }
    value = value * 10 + digit;
}

Wait, but the loop starts at the position after the sign. So, for example, if the sign is handled, then i is incremented to the first digit.

So, the loop starts from i = start (after sign) to len.

But how to track that. Let me think.

Let me code:

i = 0;

if (s[0] == '+' || s[0] == '-') {
    i++;
}

Then, check if i >= len. If yes, return -1.

Then, loop from i to len-1.

Wait, but the loop needs to process each digit. So, in code:

long value = 0;

while (i < len) {
    char c = s[i];
    if (c < '0' || c > '9') {
        return -1;
    }
    int digit = c - '0';
    if (value > LONG_MAX / 10) {
        if (digit > 0) {
            return - to 1;
        }
    }
    value = value * 10 + digit;
    i++;
}

So, after that loop, the entire string is processed. Because the loop continues until i reaches len. So, the loop must process all digits. So, if the loop ends, then the entire string is digits. So, that's correct.

So, after processing all digits, the value is stored in *out, multiplied by sign.

So:

*out = value * sign;

return 0;

But wait, what if the digits are 0? For example, the string is "0". That's valid. So, the loop processes it.

But in code, the loop would process the first digit (0), and then i becomes 1, which is equal to len (since len is 1). So, loop ends.

So, that's correct.

Now, what about the case where the string is "12345678901234567890" which is larger than LONG_MAX?

The code would detect it during processing.

So, the code seems to handle that.

Now, what about the case where the string is "123456789012345678901" (with more digits than can fit in long). The code would return -1.

Now, what about the case where the string is "0"? That's valid. So, returns 0.

Now, let's think about the code.

Putting all together:

#include <ctype.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    size_t len = strlen(s);
    size_t i = 0;

    if (s[0] == '-') {
        sign = -1;
        i++;
    } else if (s[0] == '+') {
        i++;
    }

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
        if (value > LONG_MAX / 10) {
            if (digit > 0) {
                return -1;
            }
        }
        value = value * 10 + digit;
        i++;
    }

    *out = value * sign;
    return 0;
}

Wait, but what about the case where the string is "0000"? That's valid, and the code would process it as 0. So, correct.

But what about the case where the string is "12345678901234567890" which is larger than LONG_MAX?

Let me check. For example, LONG_MAX is 2147483647 for 32-bit. So, if the string is "2147483648", then during processing:

value starts at 0. Then, for each digit, the loop checks if value is larger than LONG_MAX / 10 (which is 214748364). So, when the value is 214748364, then the next digit is 8. Then, value * 10 is 2147483640, adding 8 gives 2147483648. Which is larger than LONG_MAX. So, during the loop, the code checks if value is greater than LONG_MAX / 10. Since 214748364 is equal to LONG_MAX / 10 (2147483647 / 