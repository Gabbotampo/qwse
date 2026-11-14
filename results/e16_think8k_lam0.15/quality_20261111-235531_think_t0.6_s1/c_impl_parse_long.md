<think>
Okay, I need to write a C function called parse_long that takes a string and a pointer to a long, and parses a decimal integer. Let me think about how to approach this without using strtol or similar functions.

First, the function needs to handle an optional '+' or '-' sign. Then one or more digits. The whole string must be consumed, so if there's any extra characters after the number, it's an error.

So, step by step. Let's start by checking if the input string is NULL. If it is, return -1.

Then check if the string is empty. If it's empty, also return -1.

Next, check the first character. It could be '+' or '-', or a digit. If it's '+' or '-', we note the sign and move to the next character. But if it's a digit, we proceed. If it's neither, then it's invalid.

After handling the sign, we need to process the digits. We need to make sure there's at least one digit. So if after the sign there are no digits, that's an error.

Now, for each digit, we need to convert it to a number. We can do this by subtracting '0' from each character. But we also need to accumulate the value. For example, if the digits are '123', we start with 0, then 0*10 +1=1, then 1*10+2=12, then 12*10+3=123.

But we also need to check for overflow. Since the long can have a maximum value, we need to make sure that the accumulated value doesn't exceed that. How do we check that?

Well, the maximum value for a long is LONG_MAX. So during the accumulation, if the current value multiplied by 10 plus the next digit exceeds LONG_MAX, then it's an overflow. Similarly for negative numbers, but since we have the sign handled, maybe we can check for positive numbers first.

Wait, but the sign is handled separately. So for the positive case, during digit processing, we check if the current value is greater than LONG_MAX / 10. If so, then multiplying by 10 would exceed, even if the next digit is 0. So for each digit, we check:

if (current_value > LONG_MAX / 10) then overflow.

Or if current_value == LONG_MAX / 10 and the next digit is greater than 9, then overflow.

Same for negative numbers, but since we have a sign, maybe we can handle the absolute value first.

Wait, but the input could be negative. So let's think:

Suppose the sign is '-', then we process the digits as positive, and then apply the sign. So during processing, we can check for overflow in the positive part. If the digits form a number larger than LONG_MAX, then even with the negative sign, it's within the range of long (since LONG_MIN is -LONG_MAX -1). Wait, no. For example, if the number is -LONG_MAX -1, then it's outside the range of long. But if we have a positive number that's larger than LONG_MAX, then multiplying by -1 would make it -value, which is less than LONG_MIN. So we need to check for overflow in both positive and negative cases.

So, let's think: when processing digits, we can track the value as a positive number. Then, after processing, if the sign is negative, we check if the value exceeds LONG_MAX. Because if it's positive, then the value must be <= LONG_MAX. If it's negative, then the value must be <= LONG_MAX (since the absolute value is the same as the positive case).

Wait, no. For example, if the sign is '-', then the value is -value. So if value is greater than LONG_MAX, then -value is less than -LONG_MAX. Which is less than LONG_MIN. So that's an overflow.

So during processing, we can check if the accumulated value exceeds LONG_MAX. If so, return error.

So, during the digit processing:

Initialize value to 0.

For each digit:

Check if value > LONG_MAX / 10. If yes, overflow.

Else if value == LONG_MAX / 10 and digit > '9', then overflow.

Else, value = value * 10 + (digit - '0').

But wait, LONG_MAX is 2^63-1 for 64-bit long, but the actual value depends on the system. However, the function should use the LONG_MAX defined in the header.

So, we need to include <limits.h> to get LONG_MAX.

So the steps:

Check for NULL string: return -1.

Check if string is empty: return -1.

Check first character: if '+' or '-', then sign is set, and move to next character. Else, sign is positive.

Then, check if there are any digits left. If not, return -1.

Loop through each character:

For each digit, check if it's between '0' and '9'. If not, return -1.

Then, accumulate the value.

After processing all digits, check if the accumulated value is within the range.

But wait, what about the sign? For example, if the sign is negative, then the value is -value. So after processing the digits, we need to apply the sign.

So after processing the digits, check if the value is within the range of long when multiplied by the sign.

Wait, but the value is positive. So if sign is positive, then the value must be <= LONG_MAX. If sign is negative, then the value must be <= LONG_MAX (since -value would be >= LONG_MIN).

Wait, LONG_MIN is -LONG_MAX -1. So for example, if LONG_MAX is 9223372036854775807, then LONG_MIN is -9223372036854775808.

So if the value is 9223372036854775808, then with a negative sign, it's -9223372036854775808, which is LONG_MIN. So that's acceptable.

But if the value is 9223372036854775809, then with a negative sign, it's -9223372036854775809, which is less than LONG_MIN, so overflow.

So during processing, after accumulating the digits, we need to check:

if (sign is positive) then value <= LONG_MAX.

if (sign is negative) then value <= LONG_MAX (since -value >= LONG_MIN).

Wait, no. For example, if value is 9223372036854775808, then with sign negative, it's -9223372036854775808, which is LONG_MIN. That's allowed.

But if the value is 9223372036854775809, then with sign negative, it's -9223372036854775809, which is less than LONG_MIN. So that's an overflow.

So during processing, when we accumulate the digits, we need to check if the value exceeds LONG_MAX. Because if the value is larger than LONG_MAX, then even with a negative sign, it's an overflow.

Wait, but if the value is exactly LONG_MAX, then with a negative sign, it's -LONG_MAX, which is within the range.

So the check is: if the value after processing digits is greater than LONG_MAX, then it's an overflow.

So during the accumulation, we need to check for overflow.

So during each step, when we add a digit, we check if value * 10 + digit exceeds LONG_MAX.

But how?

For each digit, we can do:

if (value > LONG_MAX / 10) then overflow.

else if (value == LONG_MAX / 10 && digit > '9') then overflow.

But wait, the digit is a character, so we need to subtract '0' to get the numeric value.

So for example, digit is '9', then it's 9.

So during processing:

for each character c in the digits part:

digit = c - '0';

if (value > LONG_MAX / 10) return -1;

else if (value == LONG_MAX / 10 && digit > 9) return -1;

else value = value * 10 + digit;

But wait, LONG_MAX is a constant. So we can use that.

So putting this together.

Now, code steps:

Function int parse_long(const char *s, long *out) {

    // Check for NULL
    if (s == NULL) {
        return -1;
    }

    // Check empty string
    if (*s == '\0') {
        return -1;
    }

    // Determine sign
    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    // Now process digits
    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }

        // Check for overflow
        if (value > LONG_MAX / 10) {
            return -1;
        } else if (value == LONG_MAX / 10) {
            if (c > '9') {
                return -1;
            }
        }

        value = value * 10 + (c - '0');

        s++;
    }

    // After processing all digits, check if the value is within range
    // Wait, but during processing, we checked for overflow. So if we reach here, it's okay?

    // Wait, no. Because the value could be 0, and after processing digits, but the string is empty. Wait, no. Because the loop runs while *s != '\0', so after processing, the entire string is consumed.

    // So after the loop, we have processed all characters. So the entire string is consumed.

    // So, we can assign the value with the sign.

    *out = sign * value;

    return 0;
}

Wait, but what if the string is something like "+123"? Then after the sign, the digits are processed. But what if the string is just "+"? Then after the sign, s is pointing to '\0', so the loop doesn't run, and value remains 0. Then *out is 0 * sign = 0. But that's incorrect because the string is "+" which is invalid. Because there are no digits after the sign.

Wait, right. Because the problem states that after the optional sign, there must be one or more digits. So in the code above, after handling the sign, we need to check that there is at least one digit.

So in the code, after handling the sign, if s is pointing to '\0', then there are no digits. So return -1.

So adding that check:

After handling the sign, check if s is pointing to '\0' (i.e., the string was just "+" or "-"), then return -1.

So modifying the code:

After handling the sign:

if (*s == '\0') {
    return -1;
}

Because after the sign, there must be at least one digit.

So, let's adjust the code:

Inside the function:

if (s == NULL) return -1;

if (*s == '\0') return -1;

// handle sign

if (sign handling code)

then:

if (*s == '\0') return -1;

then process digits.

So, in code:

// handle sign

if (*s == '-') {
    sign = -1;
    s++;
} else if (*s == '+') {
    s++;
}

// Check if after sign, there are digits
if (*s == '\0') {
    return -1;
}

Then process digits.

So that's important. Because if the input is "+", then after sign handling, s is pointing to '\0', so we return -1.

So that's fixed.

Now, what about the case where the string is "123"? Then after sign handling, s is pointing to '1', then process digits.

Now, the code:

But wait, in the loop, we check each character. So after processing the digits, s is pointing to '\0'.

So the code is okay.

Now, what about the case where the string is "-123"? Then after sign handling, s is pointing to '1', then process digits.

Now, what about leading zeros? Like "0123"? The problem says it's allowed? Because the problem says "one or more digits". So leading zeros are allowed. So "0123" is parsed as 123.

But the function should handle that. So the code is okay.

Now, check for overflow.

For example, if the string is "9223372036854775808", which is 2^63, which is larger than LONG_MAX (which is 2^63-1 for a 64-bit long). So during processing, when we process the last digit, the value would be 9223372036854775808. Let's see.

Suppose value is LONG_MAX / 10. Let's see:

LONG_MAX is 9223372036854775807.

LONG_MAX / 10 is 922337203685477580.

Then, if the next digit is 8, then value * 10 + 8 = 922337203685477580 * 10 + 8 = 9223372036854775808. Which is larger than LONG_MAX. So during processing, when we check value > LONG_MAX / 10, which is 922337203685477580, then value is 922337203685477580, which is equal to LONG_MAX / 10. Then, the digit is 8. So we check if value == LONG_MAX /10 and digit > 9? No, digit is 8. So it's okay. Then value becomes 9223372036854775808. But that's larger than LONG_MAX. So the code would not catch that overflow here. Wait, because the check is value > LONG_MAX /10, which is not true. value is equal to LONG_MAX /10. So the code proceeds. Then, when we multiply by 10 and add 8, the value becomes larger than LONG_MAX.

But how to check that? Because the code checks during each step. So in this case, the code would allow the value to be 9223372036854775808, which is beyond LONG_MAX. So the code would return 0, but the value is out of range.

Ah, so the code's current check is not sufficient. Because when value is exactly LONG_MAX /10, and the digit is 8, then the code allows it. But the new value is value *10 + digit = (LONG_MAX /10)*10 + digit. Which is LONG_MAX + digit. So if digit is 8, then it's LONG_MAX +8, which is larger than LONG_MAX.

So the code's check for value == LONG_MAX /10 and digit >9 is not sufficient. Because in this case, digit is 8, which is <=9, but the new value is larger than LONG_MAX.

So how to handle that?

We need to check if value *10 + digit exceeds LONG_MAX.

But how to compute that without overflow?

We can check:

if (value > LONG_MAX / 10) → overflow.

else if (value == LONG_MAX / 10) → check if digit > 9? No, digit is between 0-9. So if digit is 9, then value *10 +9 = (LONG_MAX /10)*10 +9 = LONG_MAX +9. Which is larger than LONG_MAX. So in that case, it's overflow.

So the check should be:

if (value == LONG_MAX /10) and (digit > 9), then overflow.

Wait, but digit can't be larger than 9. Because we already checked that the character is between '0' and '9'.

So in the code, after checking that c is between '0' and '9', then digit is between 0 and 9.

So, when value is LONG_MAX /10, then adding any digit (0-9) would result in value *10 + digit = LONG_MAX + digit.

Which is larger than LONG_MAX. So that's an overflow.

So the code's current check for value == LONG_MAX /10 and digit >9 is not correct. Because digit can't be >9. So the code should check if value == LONG_MAX /10, then any digit (0-9) would cause overflow. So in that case, return -1.

So the code should be:

if (value > LONG_MAX /10) → overflow.

else if (value == LONG_MAX /10) → overflow.

So in code:

if (value > LONG_MAX / 10) {
    return -1;
} else if (value == LONG_MAX / 10) {
    return -1;
}

Wait, but that would return -1 even if the digit is 0. Because value == LONG_MAX /10, and digit is 0. So value *10 +0 = LONG_MAX +0 = LONG_MAX. Which is okay.

Wait, no. Wait, LONG_MAX /10 *10 is LONG_MAX. So if value is LONG_MAX /10, then multiplying by 10 gives LONG_MAX. Adding digit (0-9) would give LONG_MAX + digit. Which is larger than LONG_MAX. So that's an overflow.

So in that case, any digit when value is exactly LONG_MAX /10 would cause overflow. So in code, when value == LONG_MAX /10, then we must return -1.

But wait, what if the digit is 0? Then the value would be LONG_MAX +0 = LONG_MAX, which is okay. Wait, no. Because value is LONG_MAX /10. Let me take an example.

Suppose LONG_MAX is 999. Then LONG_MAX /10 is 99. Then if value is 99, and digit is 9. Then value *10 +9 = 99*10+9=999. Which is equal to LONG_MAX. So that's okay.

But if value is 99 and digit is 0, then value *10 +0 = 990. Which is less than 999. So that's okay.

Wait, but in this case, LONG_MAX is 999. So value is 99, digit is 0: 99 *10 +0 = 990. Which is less than 999. So no overflow.

So the code's current check is incorrect. Because when value is LONG_MAX /10, and digit is 0, then it's okay.

So the problem is that the check should be:

if (value > LONG_MAX /10) → overflow.

else if (value == LONG_MAX /10) → check if digit > (LONG_MAX %10). Because if digit is larger than the remainder, then adding it would exceed.

Wait, let's think again.

We have value *10 + digit <= LONG_MAX ?

We can write:

value *10 + digit <= LONG_MAX ?

Which is equivalent to:

digit <= LONG_MAX - value *10.

But value is LONG_MAX /10.

So:

digit <= LONG_MAX - (LONG_MAX /10)*10.

Which is LONG_MAX - (LONG_MAX - (LONG_MAX %10))).

Which is LONG_MAX %10.

So, if digit is <= LONG_MAX %10, then it's okay.

Otherwise, overflow.

So for example, if LONG_MAX is 999, then LONG_MAX /10 is 99, and LONG_MAX %10 is 9. So digit can be 0-9 (since 9 is the remainder). So when value is 99, any digit is allowed.

Wait, but 99*10 +9 = 999 which is equal to LONG_MAX. So it's okay. But if LONG_MAX is 999, and value is 99, and digit is 9 → okay. But if value is 99, and digit is 10 → which is not possible because digits are 0-9.

So in this case, when value is LONG_MAX /10, digit can be any 0-9, and it's okay.

So why did I think earlier that adding any digit to value (LONG_MAX /10) would cause overflow?

Because I thought that value *10 is LONG_MAX, and adding digit would make it LONG_MAX + digit. But that's only true if value is exactly LONG_MAX /10. For example, if LONG_MAX is 999, and value is 99. Then 99 *10 = 990. Which is less than 999. So adding digit (say 9) gives 999. Which is okay.

So the code's check was wrong. The correct check is:

if (value > LONG_MAX /10) → overflow.

else if (value == LONG_MAX /10) → check if digit > (LONG_MAX %10). If yes, overflow.

Else, proceed.

So in code:

if (value > LONG_MAX / 10) {
    return -1;
} else if (value == LONG_MAX / 10) {
    if (digit > (LONG_MAX % 10)) {
        return -1;
    }
}

So that's the correct way to check.

But how do we compute LONG_MAX %10?

We can compute it once, perhaps.

So in the code, during the digit processing:

long remainder = LONG_MAX % 10;

Then, in the check:

if (digit > remainder) → return -1.

But since the digit is between 0-9, this would work.

So modifying the code:

Inside the loop:

char c = *s;

digit = c - '0';

if (value > LONG_MAX / 10) {
    return -1;
} else if (value == LONG_MAX / 10) {
    if (digit > (LONG_MAX % 10)) {
        return -1;
    }
}

value = value *10 + digit;

s++;

So this would handle the case where value is exactly LONG_MAX /10 and the digit is larger than the remainder.

For example, if LONG_MAX is 999, then remainder is 9. So if digit is 9 → okay. If digit is 10 → not possible. So no problem.

Another example: if LONG_MAX is 1000, then LONG_MAX /10 is 100, remainder is 0. So if value is 100, and digit is 0 → okay. If digit is 1 → 100*10 +1 = 1001 > 1000 → overflow. So the code would return -1.

So this check is correct.

So the code needs to be adjusted to include this check.

So putting it all together.

Now, code steps:

Include headers: <limits.h> for LONG_MAX.

Function:

int parse_long(const char *s, long *out) {

    if (s == NULL) {
        return -1;
    }

    if (*s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    // Check if after sign, there are digits
    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    long remainder = LONG_MAX % 10;

    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }

        int digit = c - '0';

        if (value > LONG_MAX / 10) {
            return -1;
        } else if (value == LONG_MAX / 10) {
            if (digit > remainder) {
                return -1;
            }
        }

        value = value * 10 + digit;
        s++;
    }

    *out = sign * value;
    return 0;
}

Wait, but what about the case where the value is zero? Like the string is "0"? Then after sign handling, s is pointing to '0'. Then the loop runs once. value starts as 0. Then, in the loop:

digit is 0.

value is 0, which is equal to LONG_MAX /10? Only if LONG_MAX is 0, which is not the case.

So the code proceeds. value becomes 0*10 +0 =0. Then, the loop ends. So *out is 0, which is correct.

Another case: "123". The code processes each digit, and returns 123.

Now, what about overflow in the case where the value is exactly LONG_MAX /10 and the digit is equal to remainder?

For example, LONG_MAX is 999. remainder is 9. value is 99, digit is 9. Then value becomes 999, which is correct.

Another case: LONG_MAX is 1000. remainder is 0. So if value is 100, digit is 0. Then value becomes 1000, which is correct.

But if value is 100 and digit is 1, then digit > remainder (0), so returns -1.

So this seems correct.

Now, what about the case where the string is "-2147483648"? For 32-bit long, LONG_MAX is 2147483647. So the value is 2147483648. sign is -1. So *out is -2147483648, which is LONG_MIN. So that's correct.

In code:

value starts as 0.

Processing digits:

At each step, value is checked against LONG_MAX /10.

For example, when processing the last digit:

value is 214748364 (assuming the digits are processed step by step). Then, LONG_MAX is 2147483647. LONG_MAX /10 is 214748364. remainder is 7.

digit is 8. So value == LONG_MAX /10 → 214748364 == 214748364. digit (8) > remainder (7). So returns -1.

Wait, but that's incorrect. Because the actual value is 2147483648, which is larger than LONG_MAX (2147483647). So the code returns -1, which is correct.

So the code handles that.

So the code now should handle all overflow cases.

Now, check for empty string. The code returns -1.

Check for NULL string: returns -1.

Check for "+", returns -1.

Check for "123", returns 123.

Check for "-123", returns -123.

Check for "0", returns 0.

Check for "000123", returns 123.

Now, what about leading zeros? Like "000"? Then value is 0, which is okay.

Now, the code seems correct.

Now, what about the case where the string is "123abc"? The code processes up to 'c', but 'c' is not a digit. So returns -1.

Another case: "12345678901234567890" which is longer than the maximum allowed digits for long. The code would process each digit, and during the processing, when value exceeds LONG_MAX /10, returns -1.

So the code should handle all cases.

Now, include the headers. We need <limits.h> for LONG_MAX.

So the code should include:

#include <limits.h>

But the problem says to include the headers needed. So the code should include <limits.h> and possibly <stdio.h> if needed, but since the function doesn't use any other headers, just <limits.h> is needed.

So the complete code:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) {
        return -1;
    }

    if (*s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    long remainder = LONG_MAX % 10;

    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }

        int digit = c - '0';

        if (value > LONG_MAX / 10) {
            return -1;
        } else if (value == LONG_MAX / 10) {
            if (digit > remainder) {
                return -1;
            }
        }

        value = value * 10 + digit;
        s++;
    }

    *out = sign * value;
    return 0;
}

Yes, this should work.
</think>

```c
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) {
        return -1;
    }

    if (*s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    long remainder = LONG_MAX % 10;

    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }

        int digit = c - '0';

        if (value > LONG_MAX / 10) {
            return -1;
        } else if (value == LONG_MAX / 10) {
            if (digit > remainder) {
                return -1;
            }
        }

        value = value * 10 + digit;
        s++;
    }

    *out = sign * value;
    return 0;
}
```