<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and parses a decimal integer. The function should return 0 on success and -1 on error. Let me think about how to approach this without using strtol or similar functions.

First, the string can start with an optional '+' or '-'. Then it must have one or more digits. The entire string must be consumed, so if there's any extra characters, it's an error.

So, steps for the function:

1. Check if the input string is NULL. If so, return -1.
2. Check if the string is empty. If so, return -1.
3. Determine the sign. If the first character is '+' or '-', then note the sign and move to the next character. Otherwise, the sign is positive.
4. Now, parse the digits. We need to check each character is a digit. Also, we need to handle the value not exceeding the range of long. But how to do that without using strtol?

Wait, the problem says not to use strtol, so I need to manually process the digits and check for overflow.

So, let's think about the steps:

- After handling the sign, iterate through each character in the string, checking if they are digits.
- For each digit, convert it to a value (like subtracting '0') and accumulate the number.
- But since long can be 64 bits, but in C, the size depends on the platform. However, the problem says to check if the value is outside the range of long. So I need to check if the number is within LONG_MIN and LONG_MAX.

But how to do that manually? Well, I can track the value as a long, and during parsing, check for overflow.

But what about the case where the digits are more than what can fit in a long? For example, if the string is "12345678901234567890" and the long is 32-bit, then that's an overflow.

So, during the parsing of each digit, we need to check if adding the next digit would cause the value to exceed the limits.

But how to handle that? Let's think.

Let me first define the sign. Let's say sign is 1 for positive, -1 for negative.

Then, for the digits:

Initialize a variable value to 0.

For each character in the string (after the sign):

- Check if it's a digit. If not, return error.
- Convert the digit to its numeric value (c - '0').
- Multiply the current value by 10 and add the digit. But check for overflow.

Wait, but if the value is already very large, multiplying by 10 could overflow. So, for each step, we need to check if the new value is within the range.

But how to check for overflow? For example, if the current value is LONG_MAX / 10, and the next digit is 8, then multiplying by 10 would be LONG_MAX, but adding the digit would be LONG_MAX + (digit). Wait, no: for example, if the current value is 123, and we add a digit, it's 123 * 10 + digit.

So, during each step, we can check if the current value * 10 + digit exceeds LONG_MAX. But how to compute that?

We can compute temp = value * 10 + digit. If temp exceeds LONG_MAX, then overflow.

But what about underflow? For negative numbers, the value can be as low as LONG_MIN. So when the sign is negative, we need to check if the value is less than LONG_MIN.

But let's think: when the sign is negative, the value is negative. So during parsing, the value is positive, and then multiplied by the sign.

So, the steps would be:

- Check for sign.
- Parse the digits into a positive value.
- Then apply the sign.
- Check if the final value is within the range of long.

But during parsing the digits, we need to check for overflow. For example, if the digits are "2147483648" (for 32-bit long, which is 2^31-1 = 2147483647). So, the value would be 2147483648, which is larger than LONG_MAX (assuming 32-bit). So that's an error.

So, during parsing, for each digit, we can calculate the new value and check if it's within the range.

But how to do that without using strtol?

Let me outline the code steps:

Function parse_long(const char *s, long *out) {

    if (s == NULL) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        // Check for overflow
        // current value is value, next digit is (c - '0')
        long new_value = value * 10 + (c - '0');
        if (new_value < 0 || new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    // After parsing all digits, check if value is within range
    long final_value = sign * value;
    if (final_value < LONG_MIN || final_value > LONG_MAX) {
        return -1;
    }

    *out = final_value;
    return 0;
}

Wait, but what about when the digits are zero? Like "0" is valid. Also, the string must have at least one digit. So after handling the sign, the rest of the string must be non-empty and digits.

Wait, in the code above, after handling the sign, the loop checks each character until the end. So if the string is just "+", then after the sign, s points to the end, so the loop doesn't run. Then value is 0, and final_value is 0 * sign (which is +1 or -1). But that would be 0 or -0, which is okay. But the original string is "+", which is invalid because there are no digits. So the code would return -1 because the loop doesn't run, and value is 0. But the code would then compute final_value = sign * 0 = 0, which is valid? Wait, but the original string is "+" which has no digits. So the code would return 0? No, because in the loop, the code checks each character. Let's see.

Let me take an example: s is "+", then after the sign, s is pointing to the end. The loop is while (*s != '\0'), which is false. So the loop doesn't run. Then value is 0, and final_value is 0. But the string is "+", which has no digits. So that's an error. So the code would return 0, which is wrong.

Ah, right. So after handling the sign, the string must have at least one digit. So in the code, after handling the sign, we need to check that there are digits left.

So, in the code:

After handling the sign, we need to check that s is not NULL and not empty. So:

if (s == NULL || *s == '\0') return -1;

Wait, but in the code, after handling the sign, s could be pointing to the end. For example, if the input is "+", then after the sign, s is pointing to the end. So, in that case, the loop doesn't run, and value remains 0. But the string has no digits, so that's an error.

So, in the code, after handling the sign, we need to check that there are digits. So, in the code:

After handling the sign, check if s is not pointing to the end of the string. So:

if (s == NULL || *s == '\0') {
    return -1;
}

Wait, but in the code, the s is passed as const char*, and after handling the sign, s is incremented. So, after the sign handling, we need to check that s is not null and that the current character is a digit.

Wait, the original code:

After handling the sign, the loop runs while *s != '\0'. But if the sign is handled and the string is empty (like "+"), then s is pointing to the end, so the loop doesn't run. Then, value is 0, but the digits part is zero. So, the code would return 0, which is wrong.

So, in the code, after handling the sign, we need to check that there is at least one digit. So, after the sign handling, check if s is not null and *s is not '\0'.

So, adding:

if (s == NULL || *s == '\0') {
    return -1;
}

But wait, s is the original string, and after handling the sign, s is pointing to the next character. So, after the sign handling, we need to check that s is not null and that the current character is a digit.

But in the code, after the sign handling, the loop is:

while (*s != '\0') { ... }

But if the string after the sign is empty (like "+"), then s is pointing to the end, and the loop doesn't run. So, in that case, the code would proceed to compute final_value as 0, but the string was "+", which is invalid. So, we need to check that there's at least one digit after the sign.

So, the code should:

After handling the sign, check that there is at least one digit. So, after the sign handling, check if *s is not '\0'.

So, adding:

if (*s == '\0') {
    return -1;
}

But wait, in the code, after handling the sign, s is pointing to the next character. So, if the original string was "+", then after handling the sign, s is pointing to '\0', so *s is '\0', and we return -1.

So, let me adjust the code:

Inside the function:

if (s == NULL) return -1;
if (*s == '\0') return -1;

int sign = 1;
if (*s == '+' || *s == '-') {
    sign = (*s == '-') ? -1 : 1;
    s++;
}

// Now check that there is at least one digit
if (*s == '\0') {
    return -1;
}

Then, the loop proceeds.

So, in the code, after handling the sign, we check that the current s is not null and not end of string.

Now, the loop:

long value = 0;

while (*s != '\0') {
    char c = *s;
    if (c < '0' || c > '9') {
        return -1;
    }
    long new_value = value * 10 + (c - '0');
    if (new_value < 0 || new_value > LONG_MAX) {
        return -1;
    }
    value = new_value;
    s++;
}

But wait, what if the digits are more than what can fit in a long? For example, if the digits are "2147483648" (assuming 32-bit long, which is 2147483647). Then, during the parsing, when we process the 8th digit, the value would be 2147483648, which is larger than LONG_MAX. So the code would return -1.

But how to handle the case where the digits are "0"? That's valid, and the code would process it.

Now, after parsing all the digits, we compute the final value as sign * value.

But wait, what if the value is 0 and the sign is negative? That would be -0, which is 0. So that's okay.

Now, after that, we need to check if the final value is within the range of long. Wait, but during the parsing, we already checked that new_value is <= LONG_MAX. So, after applying the sign, could it go out of range?

For example, if the value is LONG_MAX and the sign is positive, then final_value is LONG_MAX. If the value is LONG_MAX and sign is negative, then final_value is -LONG_MAX, which is within the range. Wait, no. Because LONG_MIN is -LONG_MAX for signed integers. So, if the sign is negative, and the value is LONG_MAX, then final_value is -LONG_MAX, which is within the range. But what if the value is LONG_MAX and the sign is positive? That's okay. But if the value is something like (LONG_MAX + 1), then it would be overflow. But during parsing, the code checks that new_value is <= LONG_MAX. So the value is already within the range. So when we multiply by the sign, it's possible that the final value is within the range.

Wait, let's think. Suppose the value is 1000000000, and the sign is positive. Then final_value is 1000000000, which is within range if LONG_MAX is larger than that. But if the value is 1000000000 and the sign is negative, then the final value is -1000000000, which is within the range if LONG_MIN is less than or equal to that.

But during parsing, the code checks that the value is <= LONG_MAX. So when we apply the sign, the final value could be as low as -LONG_MAX (if the value is LONG_MAX and sign is negative), which is within the range. So the check after applying the sign may not be necessary? Or is there a case where the value is within the range when positive but becomes out of range when multiplied by the sign?

Wait, no. Because if the value is within the range of [0, LONG_MAX], then multiplying by -1 gives [-LONG_MAX, 0], which is within the range of long. So the final value is always within the range. Therefore, the check after applying the sign is redundant.

But wait, what if the value is 0? Then sign * value is 0, which is okay. So, during parsing, the code already ensures that the value is within [0, LONG_MAX], so the final value is within [-LONG_MAX, LONG_MAX]. So the check after the sign is not needed.

But wait, let's think again. Suppose the value is 0, and the sign is -1. Then final_value is 0, which is okay. So the code can proceed to store the final value.

But what about when the value is LONG_MAX and the sign is -1? Then the final value is -LONG_MAX, which is within the range. So no problem.

So, in the code, the check for overflow during the parsing is sufficient.

But what about when the value is 0 and the sign is positive? Then it's 0, which is okay.

So, the code can proceed to store the value as sign * value.

But wait, the code in the loop checks that new_value is <= LONG_MAX. But what about if the value is 0 and the sign is negative? Then the final value is 0 * -1 = 0, which is okay.

But during the loop, the code checks that new_value is <= LONG_MAX. So the value is always between 0 and LONG_MAX. So the final value is between -LONG_MAX and LONG_MAX.

So, the code can proceed to store the final value.

So, the code can be:

After parsing the digits, compute final_value = sign * value.

Then, store *out = final_value and return 0.

But what about the case where the value is 0 and the sign is negative? Like "-0"? That's valid, and the function should return 0.

So, the code should be correct.

Now, let's test some cases.

Case 1: s is "123", out should be 123. The code would parse 1, 2, 3. value is 123, sign is 1. final_value is 123. Return 0.

Case 2: s is "-456", sign is -1, value is 456. final_value is -456. Return 0.

Case 3: s is "+0", sign is 1, value is 0. final_value is 0. Return 0.

Case 4: s is "0", sign is 1, value is 0. Return 0.

Case 5: s is "+", after sign handling, s is at the end. The code checks if *s is '\0' (yes), returns -1.

Case 6: s is "123a", after parsing digits, the loop would process '1','2','3', then the next character is 'a', which is invalid. Return -1.

Case 7: s is "2147483648" (assuming 32-bit long, which is 2^31-1=2147483647). Then during parsing, when the code processes the 8th digit (the 8), the value would be 2147483648. Then new_value = 2147483648, which is larger than LONG_MAX (2147483647), so returns -1.

Case 8: s is "12345678901234567890" (a very long number). The code would check during each step if the new_value is within LONG_MAX. If it exceeds, returns -1.

Now, what about the case where the value is exactly LONG_MAX? For example, if the string is "2147483647" (for 32-bit long), then the code would process it, and the final value is 2147483647, which is correct.

So, the code seems correct.

But wait, in the code, during the loop, the code checks if new_value is <0 or > LONG_MAX. But what if the new_value is negative? How can that happen?

For example, if the value is 0, and the next digit is 0, then new_value is 0. But if the value is negative? No, because during the loop, the value is always non-negative. Because we start with value 0, and each step adds a digit, so the value is non-negative. So new_value can't be negative. So the check for new_value <0 is redundant. But it's safe to include.

But in the code, the check is new_value <0 || new_value > LONG_MAX. Since new_value is always non-negative, the first condition is redundant, but it's okay.

So, the code is correct.

Now, what about the case where the string is "000"? That's valid, and the code would parse it as 0.

Now, the code needs to include the headers. Since we are using long, we need to include stdlib.h? Or is it in stdio.h? Well, in C, the long type is part of the standard, but the constants like LONG_MAX and LONG_MIN are defined in <limits.h>.

So, the function needs to include <limits.h> to use LONG_MAX and LONG_MIN.

Wait, in the code, we are comparing new_value to LONG_MAX, so we need to include <limits.h>.

Also, the function is declared as returning int, and taking a const char* and a long*.

So, the code should include <limits.h> and <stdlib.h>? Or just <limits.h>?

Well, the code uses long, which is part of the standard, but the constants LONG_MAX and LONG_MIN are in <limits.h>.

So, the code needs to include <limits.h> for LONG_MAX.

So, the function should have:

#include <limits.h>

But what about the function's return type? The function returns int, which is part of the standard.

So, the code should include the necessary headers.

So, putting it all together:

The code:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    if (*s == '\0') return -1; // no digits after sign

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        long new_value = value * 10 + (c - '0');
        if (new_value < 0 || new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}

Wait, but what if the value is 0 and the sign is -1? Then *out is 0, which is correct.

Now, test case where the string is "12345678901234567890" and the value is larger than LONG_MAX. The code will return -1.

Now, what about the case where the string is "9223372036854775807" (which is the maximum value for a 64-bit signed long, assuming that's the case). Then, the code would parse it correctly.

But what if the string is "9223372036854775808" (for 64-bit long, which is 2^63-1). Then, the code would return -1.

So, the code seems correct.

But what about the case where the string is "0" or "000"?

The code would process it correctly, as value would be 0.

Now, the code also checks that after the sign, there is at least one digit. So, for example, the string "+" is invalid, as there are no digits.

Another case: "1234567890" (10 digits). For 32-bit long, that's 1,234,567,890 which is larger than 2,147,483,647? No, 1,234,567,890 is less than 2,147,483,647. So it's okay. So the code would parse it as 1234567890.

But if the string is "2147483648", then the code would process the digits:

value starts at 0.

After first digit 2: new_value = 2.

After 1: 21.

Then 4: 214, etc. When the code reaches the last digit, which is 8, the value would be 2147483648. Then, new_value is 2147483648, which is larger than LONG_MAX (2147483647). So returns -1.

So, correct.

Now, the code seems to handle all cases.

Now, the function returns -1 on error, and leaves *out unchanged. So, in case of error, the out is not modified. Which is correct.

So, the code should be correct.
</think>

```c
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        long new_value = value * 10 + (c - '0');
        if (new_value < 0 || new_value > LONG_MAX) {
            return -1;
        }
        value = new_value;
        s++;
    }

    *out = sign * value;
    return 0;
}
```