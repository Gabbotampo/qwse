<think>
Okay, I need to write a C function called parse_long that takes a string and a pointer to a long, and parses the string into a long integer. The function should return 0 on success and -1 on error. Let me think about the steps.

First, I should check if the input string is NULL. If it is, return -1. Then, check if the string is empty. If it's empty, also return -1. 

Next, handle the optional sign. The string can start with '+' or '-'. So I need to check the first character. If it's '+' or '-', I'll note the sign and move to the next character. But if there's no sign, just proceed with the digits.

Then, I need to process the digits. Each character from the current position should be a digit. If any character is not a digit, it's an error. Also, I need to accumulate the digits into the long value. But wait, there's a possibility of overflow. So I have to check if adding the next digit would exceed the maximum or minimum long value.

Hmm, how do I handle overflow? Well, I can check the current value multiplied by 10 plus the new digit. But since long can be 32 or 64 bits, maybe I should use a loop where I check after each digit. For example, if the current value is greater than LONG_MAX / 10, then multiplying by 10 would overflow. Or if it's equal to LONG_MAX / 10 and the next digit is greater than 9, then it's an overflow. Same for negative numbers with LONG_MIN.

Wait, but the problem says to not use strtol or similar functions. So I have to implement the parsing manually.

So the plan is:

1. Check for NULL or empty string.
2. Check for sign.
3. Iterate through each character, ensuring they are digits.
4. Build the number step by step, checking for overflow at each step.
5. If all characters are processed and no error, apply the sign and return 0. Otherwise, return -1.

Let me think about the overflow checks. Suppose we have a current value 'val'. For each new digit 'd', we check if val > (LONG_MAX - d) / 10. If yes, overflow. Similarly for negative numbers, if val < (LONG_MIN + d) / 10, then underflow.

Wait, but when dealing with negative numbers, the sign is applied after parsing. So during parsing, we can treat the number as positive, then apply the sign at the end. So maybe I should first parse the absolute value, then multiply by the sign.

So steps:

- Check for sign. If present, set a sign variable (1 or -1) and start parsing from next character. Else, sign is 1.
- Then, parse each digit. Initialize val to 0.
- For each character c in the string (after sign):
   - If c is not a digit, return error.
   - Convert c to digit d = c - '0'.
   - Check if val > (LONG_MAX - d) / 10. If yes, overflow.
   - Else, val = val * 10 + d.
- After processing all digits, apply sign: val *= sign.
- Then, check if val is within LONG_MIN and LONG_MAX. Wait, but during parsing, we already checked for overflow, so maybe that's redundant? But perhaps during the loop, if the digits are processed correctly, then val should be within range. However, if the sign is negative and val is exactly LONG_MAX, then multiplying by -1 would give -LONG_MAX, which is within range. So maybe the overflow check during parsing is sufficient.

Wait, let's think: For example, if the string is "2147483648" (assuming long is 32-bit). Then during parsing, when we get to the last digit, val is 214748364. Then next digit is 8. Check if val > (LONG_MAX - 8)/10. LONG_MAX is 2147483647. (2147483647 -8)/10 = 214748363.9. So val is 214748364, which is greater than that. So overflow occurs. So returns -1.

Yes, that seems right.

Now, code structure:

#include <limits.h> // for LONG_MAX and LONG_MIN

int parse_long(const char *s, long *out) {
    if (s == NULL || *s == '\0') {
        return -1;
    }

    int sign = 1;
    if (*s == '+' || *s == '-') {
        sign = (*s == '-') ? -1 : 1;
        s++;
    }

    long val = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        // Check for overflow
        if (val > (LONG_MAX - digit) / 10) {
            return -1;
        }
        val = val * 10 + digit;
        s++;
    }

    val *= sign;
    *out = val;
    return 0;
}

Wait, but what if the string is "0"? That should be okay. Also, what about leading zeros? Like "00123"? According to the problem statement, it's allowed because it's digits. So that's fine.

Wait, but what about the case where the string is "-0"? The code would set sign to -1, then parse 0, then multiply by -1, resulting in 0. Which is correct.

But what about when val is zero and we have leading zeros? Like "000"? It would parse as 0, which is correct.

Another edge case: "9223372036854775807" (assuming 64-bit long, but LONG_MAX is 9223372036854775807). So the code should parse that correctly.

But what if the string is "9223372036854775808"? Then during parsing, when we process the last digit, val is 922337203685477580, and the next digit is 8. Check val > (LONG_MAX -8)/10. Since LONG_MAX is 9223372036854775807, (LONG_MAX -8)/10 is 9223372036854775807 -8 = 9223372036854775799, divided by 10 is 922337203685477579.9. So val is 922337203685477580 which is larger than that. So returns -1. Correct.

But what about when the number is exactly LONG_MAX? Like "2147483647" for 32-bit. Then during parsing, each digit is added, and when the last digit is processed, val is 2147483647. Then multiplied by sign (assuming positive). So that's okay.

Wait, but in the code, when checking overflow, we have val > (LONG_MAX - digit)/10. Let's see for the last digit. Suppose val is 214748364, digit is 7. Then (LONG_MAX -7)/10 = (2147483647 -7)/10 = 2147483640 /10 = 214748364. So val is equal to that. So it's okay. So val *10 +7 = 2147483647, which is correct.

So the code seems okay.

But what about if the string is "-2147483648" (assuming 32-bit long, LONG_MIN is -2147483648). Then the sign is -1, and the digits are parsed as 2147483648. Wait, but during parsing, when we process the digits, val starts at 0. Let's see:

Processing digits: 2,1,4,7,4,8,3,6,4,8.

At each step, check val > (LONG_MAX - digit)/10. For example, when val is 214748364, digit is 8. (LONG_MAX -8)/10 = (2147483647 -8)/10 = 2147483639 /10 = 214748363.9. val is 214748364, which is greater than that. So returns -1. But that's wrong because "-2147483648" is exactly LONG_MIN.

Ah, here's a problem. Because when parsing the absolute value, we're treating it as a positive number. So when the digits are "2147483648", which is larger than LONG_MAX (2147483647), so during parsing, when we get to the last digit, val would be 214748364, digit 8. val *10 +8 = 2147483648, which is larger than LONG_MAX. So the code would return -1. But in reality, for negative numbers, we need to check if the absolute value is <= LONG_MAX.

Wait, but the code checks for overflow during parsing. So when parsing the digits for a negative number, the code would treat them as positive. So for "-2147483648", the digits are "2147483648", which is 2147483648. But LONG_MAX is 2147483647, so when processing the last digit, val is 214748364, digit is 8. val > (LONG_MAX -8)/10? (LONG_MAX -8) is 2147483639. Divided by 10 is 214748363.9. val is 214748364, which is larger. So returns -1. But "-2147483648" is a valid number (LONG_MIN). So the code would incorrectly return -1 here.

Ah, that's a problem. So the overflow check during parsing is not sufficient for negative numbers. Because for negative numbers, the maximum absolute value is LONG_MAX. So when parsing a negative number, the digits should be <= LONG_MAX. So during parsing, we need to check if the current value (as positive) is <= LONG_MAX when multiplied by sign.

Wait, but how can we handle that? Because during parsing, we are building the absolute value. So after parsing, we multiply by sign. So after parsing, we need to check if the absolute value is within the range.

Wait, maybe the code should check after parsing all digits whether the value is within the range. Because during parsing, the overflow check is for when multiplying by 10 and adding the next digit. But in the case of the minimum value, the absolute value is exactly LONG_MAX. So when parsing "2147483648" as a positive number, it's overflow. But when it's part of a negative number, it's okay.

So perhaps the code needs to check after parsing whether the value is within the range. For example, after parsing the digits, we have val. Then:

if (sign == 1) {
    if (val > LONG_MAX) return -1;
} else {
    if (val > (LONG_MAX * -1)) return -1; // but wait, LONG_MIN is -LONG_MAX -1 for signed integers. Wait, no. For 32-bit long, LONG_MIN is -2147483648, which is -(2^31). LONG_MAX is 2147483647. So for negative numbers, the absolute value can be up to LONG_MAX. So when sign is -1, the value is -val. So val must be <= LONG_MAX.

So after parsing, we need to check if (sign == 1 && val > LONG_MAX) or (sign == -1 && val > LONG_MAX). Because in that case, the value would be outside the range.

Wait, no. For example, if sign is -1 and val is LONG_MAX +1, then the value would be -(LONG_MAX +1), which is less than LONG_MIN. So we need to check:

if (sign == 1 && val > LONG_MAX) return -1;
if (sign == -1 && val > LONG_MAX) return -1;

But wait, if val is exactly LONG_MAX, then sign * val is -LONG_MAX, which is valid. So the condition should be:

if (sign == 1 && val > LONG_MAX) return -1;
if (sign == -1 && val > LONG_MAX) return -1;

But wait, when sign is -1 and val is LONG_MAX, then val * sign is -LONG_MAX, which is within range. So the check should be:

if (val > LONG_MAX) return -1;

Because for sign positive, val must be <= LONG_MAX. For sign negative, val must be <= LONG_MAX as well (since -val would be >= LONG_MIN). Because LONG_MIN is -LONG_MAX -1 (if signed). Wait, no. For example, in 32-bit integers, LONG_MIN is -2147483648, which is -(2^31). LONG_MAX is 2147483647. So the maximum absolute value is LONG_MAX. So if val is 2147483648, then sign negative would make it -2147483648, which is LONG_MIN. So val can be up to LONG_MAX +1? Wait, no. Because if val is 2147483648, then when multiplied by -1, it's -2147483648, which is valid. But during parsing, the code would have detected overflow when processing the last digit. Let me re-examine.

Wait, let's take the case of "-2147483648". The digits are "2147483648". During parsing:

At the first 9 digits, val is 214748364. Then the next digit is 8. So val is 214748364, digit is 8. Check if val > (LONG_MAX -8)/10. LONG_MAX is 2147483647. So (LONG_MAX -8)/10 = (2147483647-8)/10 = 2147483639/10 = 214748363.9. val is 214748364, which is greater than that. So the code returns -1. But that's wrong because "-2147483648" is valid.

Ah, so the problem is that the overflow check during parsing is too strict for negative numbers. Because when the sign is negative, the maximum allowed absolute value is LONG_MAX. But during parsing, the code treats the digits as a positive number and checks if it exceeds LONG_MAX. However, when the sign is negative, the actual value is -val, which could be as low as LONG_MIN.

So the overflow check during parsing should be adjusted. Let me think.

For positive numbers, val must be <= LONG_MAX.

For negative numbers, val must be <= LONG_MAX (since -val >= LONG_MIN).

But during parsing, val is built as a positive number. So during parsing, the check should be:

if (val > (LONG_MAX - digit) / 10) {
    return -1;
}

But in the case where val is LONG_MAX and digit is 8, and the sign is negative, then val *10 + digit would be 2147483648, which is LONG_MAX +1. But when multiplied by -1, it's -(LONG_MAX +1), which is less than LONG_MIN. So we need to check after parsing whether val * sign is within the range.

So perhaps the code should not check during parsing for overflow, but after parsing, check if the final value is within the range.

But how to handle that during parsing? Because during parsing, we can't know the sign yet. Wait, but after parsing, we know the sign. So maybe the code should:

After parsing all digits, compute val *= sign, then check if val is between LONG_MIN and LONG_MAX.

But then, during parsing, we don't check for overflow. For example, if the digits are "2147483648", then val is 2147483648. Then multiply by sign (say, -1) to get -2147483648. Then check if that is >= LONG_MIN and <= LONG_MAX. Which it is. So that's okay.

But wait, during parsing, if the digits are "2147483648", then val is 2147483648. But during parsing, when processing the last digit, the check would be val > (LONG_MAX - digit)/10. Let's compute:

val = 214748364 (before last digit), digit =8.

(LONG_MAX -8)/10 = (2147483647 -8)/10 = 2147483639/10 = 214748363.9. val is 214748364, which is greater than that. So returns -1. But that's incorrect because after applying sign, it's valid.

So the overflow check during parsing is too strict. Therefore, we need to adjust the overflow check to account for the sign.

Hmm. How?

Maybe the overflow check should be done after parsing all digits. So during parsing, we just build val as a positive number, and then after parsing, check if val * sign is within the range.

So the code would be:

parse the digits, then:

if (sign == 1) {
    if (val > LONG_MAX) return -1;
} else {
    if (val > LONG_MAX) return -1;
}

Because for negative numbers, val * sign = -val. So val must be <= LONG_MAX to ensure -val >= LONG_MIN.

Yes. For example, if val is LONG_MAX +1, then -val is -(LONG_MAX +1), which is less than LONG_MIN. So we need to check that val <= LONG_MAX.

So the code should be modified as follows:

After parsing all digits, compute val *= sign.

Then check if val is between LONG_MIN and LONG_MAX.

But wait, after multiplying by sign, val could be out of range. So:

if (val > LONG_MAX || val < LONG_MIN) {
    return -1;
}

But how to compute val after multiplying by sign? Because during parsing, val is the absolute value.

So the code:

long val = 0;
...
val *= sign;
if (val > LONG_MAX || val < LONG_MIN) {
    return -1;
}

But wait, val could be up to LONG_MAX * 2 (if sign is positive and digits are up to 2*LONG_MAX). So after multiplying by sign, val could be larger than LONG_MAX.

So the code should check after applying the sign.

So the revised code:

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

    long val = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        // Check overflow during parsing (but not for the final case)
        // For now, just accumulate digits, assuming that after sign application, we'll check
        if (val > (LONG_MAX - digit) / 10) {
            // This could be overflow, but wait, if sign is negative, then val could be up to LONG_MAX and then multiplied by -1 is okay.
            // So maybe this check is not sufficient. Hmm.
            // Maybe during parsing, we don't check overflow, but after parsing, check if val * sign is within range.
            // So for now, remove this check and just accumulate.
            return -1;
        }
        val = val * 10 + digit;
        s++;
    }

    val *= sign;
    if (val > LONG_MAX || val < LONG_MIN) {
        return -1;
    }

    *out = val;
    return 0;
}

Wait, but the code still has the overflow check during parsing. Let's see for the case of "-2147483648". During parsing, val is 2147483648. Then multiply by sign (-1) gives -2147483648. Then check if it's between LONG_MIN and LONG_MAX. Which it is. So returns 0.

But during parsing, when processing the last digit, the code checks if val > (LONG_MAX -8)/10. Let's compute:

val is 214748364, digit is 8. (LONG_MAX -8)/10 is (2147483647 -8)/10 = 2147483639/10 = 214748363.9. val is 214748364, which is greater than 214748363.9. So returns -1. Which is wrong.

So the overflow check during parsing is causing the problem. Therefore, we need to remove that check and only check after parsing.

So the code becomes:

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

    long val = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        val = val * 10 + digit;
        s++;
    }

    val *= sign;
    if (val > LONG_MAX || val < LONG_MIN) {
        return -1;
    }

    *out = val;
    return 0;
}

But now, what about overflow during parsing? For example, if the string is "99999999999999999999" (many digits), then val could become larger than LONG_MAX, but during parsing, we don't check. Then after multiplying by sign, val could be larger than LONG_MAX, so the final check catches it.

Yes. So this code handles the case of "-2147483648" correctly.

But what about when the digits are "2147483648" (positive)? Then val becomes 2147483648, which is greater than LONG_MAX (2147483647). Then val is multiplied by 1 (sign positive), and the final check sees val > LONG_MAX, returns -1. Correct.

Another case: "2147483647" is okay. "2147483648" is invalid.

Another case: "-2147483648" is okay.

So this code should work.

But what about leading zeros? Like "000123"? It parses correctly as 123.

What about empty string? Handled by the first check.

What about "abc"? Returns -1.

What about "+0"? Parses as 0.

So this seems to handle all cases.

But wait, what if the string is "12345678901234567890"? That's more than LONG_MAX digits. For example, on 32-bit, LONG_MAX is 2147483647. So the code would parse it as val = 12345678901234567890, then multiply by sign (assuming positive), then check if val > LONG_MAX. Which it is, so returns -1.

Yes.

So the code is correct.

Now, the headers needed are stdlib.h? Or just limits.h? Because we need LONG_MAX and LONG_MIN. So we need to include limits.h.

So the final code:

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

    long val = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        val = val * 10 + digit;
        s++;
    }

    val *= sign;
    if (val > LONG_MAX || val < LONG_MIN) {
        return -1;
    }

    *out = val;
    return 0;
}

Yes, that should work.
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

    long val = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        val = val * 10 + digit;
        s++;
    }

    val *= sign;
    if (val > LONG_MAX || val < LONG_MIN) {
        return -1;
    }

    *out = val;
    return 0;
}
```