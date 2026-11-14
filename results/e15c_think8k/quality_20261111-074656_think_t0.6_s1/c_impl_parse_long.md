<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and parses a decimal integer. Let's think about the requirements.

First, the function should handle an optional '+' or '-' at the beginning. Then one or more digits. The whole string must be consumed, so if there's anything left after the number, it's an error. Also, it should check for invalid characters, like letters or other symbols. And if the value is outside the range of long, return -1.

So, I can't use strtol or similar functions. I need to implement this manually.

Let me outline the steps:

1. Check if the string is NULL or empty. If so, return -1.
2. Check the first character for '+' or '-'. If present, note the sign and move to the next character.
3. Then, parse each digit, accumulating the value. But need to handle possible overflow.
4. After parsing all digits, check if the entire string was consumed.
5. Also, check if the parsed value is within the range of long. For that, I need to know the maximum and minimum values for long. In C, LONG_MAX and LONG_MIN are defined in <limits.h>, so I should include that header.

Wait, the function needs to return -1 if the value is outside the range of long. So during parsing, I need to check if the accumulated value exceeds LONG_MAX or is less than LONG_MIN.

But how to handle that? Let's think. For each digit, we can multiply the current value by 10 and add the new digit. But if at any point the value exceeds LONG_MAX, we can return -1.

But wait, for negative numbers, we need to check if the value is less than LONG_MIN. So, for example, if the number is -1000000000000000000, which is way below LONG_MIN, then return -1.

So, let's plan the steps:

- Check for NULL or empty string: return -1.
- Check first character for sign.
- Then, iterate through the remaining characters, checking if they are digits. Also, keep track of the value.
- If any non-digit character is found, return -1.
- After processing all digits, check if the entire string was consumed.
- Then check if the value is within the range of long.

But how to handle the value? Let's think about the maximum value for a long. Let's say, for a 32-bit long, LONG_MAX is 2^31 - 1, which is 2147483647. So, during parsing, for each digit, we can check if the current value is beyond that.

But since the digits can be up to 19 digits (since long can be up to 2^63-1 for 64-bit), we need to check for overflow.

Let me think about the steps in code.

First, include headers: <limits.h> for LONG_MAX and LONG_MIN, and <stdlib.h> maybe for other functions, but not sure.

So the function:

int parse_long(const char *s, long *out) {

First, check if s is NULL. If so, return -1.

Then check if the string is empty (s[0] is '\0'), return -1.

Then, check for sign. Let's have a variable sign = 1. If the first character is '-', then sign = -1, and move to next character. If it's '+', then sign is 1, and move to next character. But if it's neither, then sign is 1, and start from first character.

Then, start parsing digits. Initialize value to 0. For each character in the string (after the sign), check if it's a digit. If not, return -1.

But during parsing, we need to check for overflow. For example, if the current value is 214748364 and the next digit is 7, then 2147483647 is okay. But if the next digit is 8, then it's 2147483648 which is more than LONG_MAX (assuming 32-bit long). So during parsing, we can check if the value exceeds LONG_MAX or is less than LONG_MIN.

But how to do that? Let's think: for each digit, we can multiply the current value by 10 and add the digit. But if the current value is already larger than LONG_MAX / 10, then adding another digit would overflow.

So for example, during processing:

for (each character c in the digits part) {
    if (value > LONG_MAX / 10) {
        return -1;
    }
    value = value * 10 + (c - '0');
}

But for negative numbers, we need to check if the value is less than LONG_MIN. So, during the parsing, if the sign is negative, then after parsing the digits, we need to check if the value is such that when multiplied by the sign, it's less than LONG_MIN.

Wait, but during parsing, for negative numbers, the digits are parsed as positive, then multiplied by -1. So during the digit parsing, we can check for overflow in the same way, but for the absolute value.

So, for example, if the sign is negative, then the value after parsing the digits is the absolute value. Then, if that value is larger than LONG_MAX, then the negative value would be less than LONG_MIN, so it's an error.

So, the approach is:

- Parse the digits as a positive number, then apply the sign.

But during the parsing of the digits, we need to check if the value exceeds LONG_MAX. Because if the digits are more than LONG_MAX, then even after applying the sign, it's invalid.

Wait, for example, if the number is -2147483648, which is LONG_MIN (assuming 32-bit long). So, if the digits are 2147483648, then the value is 2147483648, which is larger than LONG_MAX (2147483647), so the function returns -1.

So, during parsing, the digits are parsed as a positive number, and then check if it's within the range of LONG_MAX. Then, after applying the sign, check if it's within LONG_MIN and LONG_MAX.

So, during the parsing of digits, for each step, check if the value exceeds LONG_MAX. For example, if the current value is 214748364 and the next digit is 7, then 214748364 * 10 + 7 = 2147483647, which is okay. If the next digit is 8, then 214748364 * 10 + 8 = 2147483648, which is over.

So, during parsing, the code would be:

value = 0;

for (each character in digits part) {
    if (value > LONG_MAX / 10) {
        return -1;
    }
    value = value * 10 + (digit);
}

But wait, if the digit is 0, then value * 10 + 0 is okay. So, the loop processes each digit.

Once the digits are parsed, then apply the sign. So, value = sign * value.

Then check if value is between LONG_MIN and LONG_MAX.

But wait, during parsing, the digits could have been up to LONG_MAX, so after applying the sign, it could be -LONG_MAX or something.

Wait, but if the digits are parsed as a positive number, then if the sign is negative, the value would be -digits. So, if digits is greater than LONG_MAX, then -digits is less than LONG_MIN. So during parsing, if the digits are larger than LONG_MAX, then the value is invalid.

So, during the digit parsing, check if value exceeds LONG_MAX, then return -1.

So, the steps:

Check for sign.

Parse digits, checking for overflow.

Then check if the entire string is consumed.

So, let's outline the code.

First, check if s is NULL: return -1.

Then, check if the string is empty: return -1.

Then, check for sign.

Initialize sign = 1.

If s[0] is '-', then sign = -1, and start from index 1.

Else if s[0] is '+', start from index 1.

Else, start from index 0.

Then, process the digits.

Initialize value = 0.

Loop through each character from the start index:

for (i = start; s[i] != '\0'; i++) {

    if (s[i] < '0' || s[i] > '9') {
        return -1;
    }

    if (value > LONG_MAX / 10) {
        return -1;
    }

    value = value * 10 + (s[i] - '0');

}

After processing all digits, check if the entire string was consumed. So, after the loop, the next character (i) should be at the end of the string. So, if the loop ends and i is not at the end, then it's an error.

Wait, the loop runs as long as s[i] is not '\0'. So, after the loop, if i is at the end of the string, then all digits are processed. Otherwise, there's more characters, which is an error.

So, after processing the digits, check if the index is at the end of the string.

So, for example, if the string is "123abc", then after processing "123", the index is at 'a', which is not end of string, so return -1.

So, code:

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    size_t start = 0;

    if (s[0] == '-') {
        sign = -1;
        start = 1;
    } else if (s[0] == '+') {
        start = 1;
    }

    long value = 0;
    for (size_t i = start; s[i] != '\0'; i++) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        // Check for overflow
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + (s[i] - '0');
    }

    // Check if the entire string is consumed
    if (s[start] == '\0') {
        // Wait, no, the loop runs as long as s[i] != '\0'. So after the loop, i is at the end.
        // Wait, for example, if the string is "123", then i starts at 0, and the loop runs for i=0,1,2, then s[3] is '\0'. So after the loop, the loop ends. So, the code after the loop needs to check if the entire string was processed.

        // Wait, the loop runs while s[i] != '\0'. So, for a string of length n, the loop will process up to i = n-1, and then check s[i] (which is s[n-1]) != '\0'. Then, after processing, the loop ends, and i is at the end of the string. So, the loop will process all digits until the end of the string.

        // Wait, no. Let me think. For example, if the string is "123", then the loop starts at i=0, and processes s[0], then s[1], then s[2], and then the loop checks s[i] (s[3] which is '\0') and exits. So, after the loop, i is 3, which is the end of the string. So, the loop has processed all the digits.

        // So, in that case, the code after the loop is okay. But how to check if all the digits were processed?

        // Wait, in the code above, the loop runs for i starting at start. So, the loop processes each character from start to the end of the string. So, if the string is "123", then the loop runs for i=0,1,2, then the loop ends. So, the code after the loop is okay. So, the entire string is consumed.

        // Wait, but what if the string is "123abc"? Then, the loop runs until i=3 (s[3] is 'a'), which is not '\0', so the loop continues. Then, the loop checks s[i] again. So, the loop will process the first three digits (i=0,1,2), then i=3, which is 'a' (so the loop continues), then check s[i] again, and so on. But in that case, the loop will process until the end of the string. So, after the loop, the code will check if the entire string was consumed.

        Wait, no. Because in the loop, the code is:

        for (size_t i = start; s[i] != '\0'; i++) {

        So, the loop will process the digits as long as s[i] is not '\0'. So, if the string is "123abc", then after processing '3', the i is 3, and s[3] is 'a', which is not '\0', so the loop continues. Then, the code checks s[i] again. So, the loop will process each character until the end of the string. So, the loop will process all characters until the end, but if any of them is not a digit, then the loop will break and return -1.

        So, the code after the loop is okay. So, after the loop, the code has processed all digits. So, the entire string is consumed.

        Wait, but suppose the string is "123", then the loop runs for i=0,1,2, and then s[i] is s[3], which is '\0', so the loop ends. So, the code after the loop is okay.

        So, the code after the loop is okay. So, the entire string is consumed. So, the code can proceed.

        But wait, if the string is "123", then the loop runs for i=0,1,2, and then the loop checks s[3] (which is '\0') and exits. So, the code has processed all digits. So, the code is correct.

        So, after processing all digits, the code can check if the entire string was consumed. Wait, but in this case, the loop has processed all digits, so the code has consumed the entire string. So, the code is okay.

        So, the code after the loop is okay. So, the code can proceed.

        So, then, the value is stored in *out as sign * value.

        But wait, what if the string is "0"? Then, the code would process it as 0, which is correct.

        But what if the string is "000"? Then, the code would process it as 0, which is correct.

        So, after parsing, the code can check if the value is within the range.

        Wait, no. Because during the digit parsing, we have already checked for overflow. So, if the digits are parsed as value, then the value is at most LONG_MAX. So, when multiplied by sign, it's between -LONG_MAX and LONG_MAX.

        Wait, but what if the digits are exactly LONG_MAX, and the sign is positive? Then it's okay. If the digits are LONG_MAX + 1, then during parsing, the code would have detected overflow.

        So, the code after parsing digits would have already checked for overflow. So, the value is within the range of long.

        So, the code can proceed to store the value in *out as sign * value.

        But wait, what about the case where the digits are "2147483648" (for a 32-bit long), which is 2147483648, which is larger than LONG_MAX (2147483647). Then during the loop, when processing the 8th digit, the code would check if value > LONG_MAX / 10. Let's see:

        Let's say the value is 214748364, then the next digit is 8. So, check if value > LONG_MAX / 10. LONG_MAX is 2147483647. LONG_MAX / 10 is 214748364.7, so 214748364. So, value is 214748364, which is equal to LONG_MAX / 10. So, value * 10 + 8 is 214748364 * 10 + 8 = 2147483648, which is larger than LONG_MAX. So, the code would check if value > LONG_MAX / 10. Since value is equal to LONG_MAX / 10, then it's not. So, the code would proceed to multiply by 10 and add 8. But that would be 2147483648, which is larger than LONG_MAX. So, the code would not detect that overflow here.

        Wait, the check is if value > LONG_MAX / 10. So, in that case, when value is exactly LONG_MAX / 10, then it's allowed. So, the code would proceed, and then after the multiplication, the value would be 2147483648, which is over.

        So, in that case, the code would not detect the overflow. So, the code would proceed, but then after the loop, the code would check if the entire string is consumed. But in this case, the code would have processed all digits, and then the value is 2147483648, which is over.

        So, the code needs to check if the value is within the range of long after parsing.

        So, perhaps the check during the loop is not sufficient. Because for example, if the digits are exactly LONG_MAX, then it's okay. But if the digits are LONG_MAX + 1, then during the loop, the code may not detect it.

        So, perhaps the code should check after the loop whether the value is within the range.

        Wait, for example, if the digits are "2147483648" (which is 2147483648), then during the loop:

        Let's track the value:

        The first digit is 2. value is 0 * 10 + 2 = 2.

        Then 1: 2*10 +1=21.

        Then 4: 21*10 +4=214.

        Then 7: 214*10 +7=2147.

        Then 4: 2147*10 +4=21474.

        Then 8: 21474*10 +8=214748.

        Then 3: 214748*10 +3=2147483.

        Then 6: 2147483*10 +6=21474836.

        Then 4: 21474836*10 +4=214748364.

        Then 8: 214748364 *10 +8=2147483648.

        So, during the loop, the code checks if value > LONG_MAX / 10. Let's compute LONG_MAX / 10 for 32-bit long: 2147483647 / 10 = 214748364.7. So, the value is 214748364, which is less than 214748364.7. So the check would pass. So the code proceeds. Then, after the loop, the value is 2147483648, which is larger than LONG_MAX. So, the code would not detect it during the loop.

        Therefore, after parsing all digits, we need to check if the value is within the range of long. Because even if during the loop we checked for overflow, we may have missed the case where the value is exactly at the upper limit and then adding another digit would make it overflow.

        So, the code needs to check after the loop whether the value is within the range.

        So, after the loop, the code can check if the value is between 0 and LONG_MAX, then apply the sign.

        So, the code:

        After parsing the digits, the value is the absolute value. Then, check if it's within 0 to LONG_MAX. If not, return -1.

        Then, multiply by sign. Then check if the result is between LONG_MIN and LONG_MAX.

        Wait, but during the loop, the code already checked for overflow. So why is there a case where the value is larger than LONG_MAX?

        For example, in the case where the digits are "2147483648", the code would have passed the check during the loop because value was 214748364, which is less than LONG_MAX / 10 (214748364.7). Then, after multiplying by 10 and adding 8, the value is 2147483648, which is larger than LONG_MAX.

        So, the code needs to check after parsing the digits.

        So, after the loop, the code should check if the value is within the range of long.

        So, the code can proceed as follows:

        After parsing the digits, check if the value is between 0 and LONG_MAX. If not, return -1.

        Then, apply the sign. Then check if the value is between LONG_MIN and LONG_MAX.

        Wait, but when the sign is negative, the value is -value. So, for example, if the value is 2147483648, then after applying the sign, it's -2147483648, which is less than LONG_MIN (assuming 32-bit long). So, the code needs to check that.

        So, the code should:

        After parsing the digits, check if the value is within 0 to LONG_MAX. If not, return -1.

        Then, apply the sign to get the final value.

        Then, check if the final value is between LONG_MIN and LONG_MAX. If not, return -1.

        But wait, how can that happen? Because during the loop, the code checked if value is within the range. For example, if the digits are "2147483648", the code would have passed the check during the loop (since value was 214748364 < 214748364.7), but after the loop, the value is 2147483648, which is larger than LONG_MAX. So, the code needs to check after the loop.

        So, the code should:

        After parsing the digits, check if the value is within the range of 0 to LONG_MAX. If not, return -1.

        So, after the loop, check if value > LONG_MAX. If yes, return -1.

        Then, apply the sign. Then check if the value is between LONG_MIN and LONG_MAX.

        So, for example:

        value = 2147483648, which is > LONG_MAX. So, return -1.

        So, the code should have:

        if (value > LONG_MAX) {
            return -1;
        }

        Then, after applying the sign:

        long result = sign * value;

        if (result < LONG_MIN || result > LONG_MAX) {
            return -1;
        }

        But wait, since value is <= LONG_MAX, and sign is either 1 or -1, then:

        result = sign * value.

        So, the maximum possible value is LONG_MAX (if sign is 1), or -LONG_MAX (if sign is -1). Which is within the range of long.

        So, the check after applying the sign is redundant, because the value is already within the range. But wait, suppose the value is LONG_MAX, and the sign is -1. Then result is -LONG_MAX, which is within LONG_MIN and LONG_MAX. So, the code is okay.

        So, the code can proceed to apply the sign, and then store the value in *out.

        So, the code after the loop:

        if (value > LONG_MAX) {
            return -1;
        }

        *out = sign * value;

        return 0;

        But wait, what about the case where the digits are "0", which is allowed. So, the code would process that.

        So, putting it all together.

        Let me code this step by step.

        First, check for NULL or empty string.

        Then, check for sign.

        Then, loop through digits, checking for overflow during each step.

        Then, check if the entire string is consumed.

        So, the code:

        int parse_long(const char *s, long *out) {
            #include <limits.h>

            if (!s) return -1;
            if (*s == '\0') return -1;

            int sign = 1;
            size_t start = 0;

            if (s[0] == '-') {
                sign = -1;
                start = 1;
            } else if (s[0] == '+') {
                start = 1;
            }

            long value = 0;
            for (size_t i = start; s[i] != '\0'; i++) {
                if (s[i] < '0' || s[i] > '9') {
                    return -1;
                }
                if (value > LONG_MAX / 10) {
                    return -1;
                }
                value = value * 10 + (s[i] - '0');
            }

            // Check if the entire string is consumed
            // Wait, the loop runs until s[i] is '\0', so after the loop, i is at the end of the string. So, the code is okay.

            if (value > LONG_MAX) {
                return -1;
            }

            *out = sign * value;
            return 0;
        }

        Wait, but what about the case where the string is "123a"? The loop would process '1', '2', '3', then i is 3. s[i] is 'a', which is not a digit. So, the loop would check s[i] (a) and return -1. So, that's correct.

        What about the case where the string is "0"? The loop would process i=0, s[i] is '0', then i becomes 1, s[i] is '\0', loop ends. Then, value is 0, which is <= LONG_MAX. So, returns 0.

        What about the case where the string is "2147483648"?

        Let's simulate:

        The loop processes each digit. Let's assume that during the loop, the code checks for overflow. For example, when the value is 214748364, then the next digit is 8. So, value is 214748364. LONG_MAX is 2147483647. So, 214748364 is less than 2147483647 / 10 (which is 214748364.7). So, the check passes. Then, value becomes 214748364 * 10 + 8 = 2147483648. Then, after the loop, the code checks if value > LONG_MAX (2147483647). Yes, so returns -1.

        So, that's correct.

        What about the case where the string is "-2147483648"?

        The code would process the '-' sign, start at 1. Then, parse the digits. The value is 2147483648. Then, after the loop, check if value > LONG_MAX. Yes. So, returns -1. Which is correct because -2147483648 is LONG_MIN, but the digits are 2147483648, which is larger than LONG_MAX.

        So, the code would return -1, which is correct.

        What about the case where the string is "1234567890123456789"?

        Let's say the digits are more than the maximum allowed. The code would check during the loop and return -1.

        So, the code seems to handle all cases.

        Now, what about the case where the string is "000"?

        The code parses 0, then returns 0. That's correct.

        What about the case where the string is "0"?

        Same as above.

        Now, the code also needs to check if the entire string is consumed. For example, the string is "123", then after the loop, the code has processed all characters. So, the code is okay. But what if the string is "12345", and the code has parsed all digits, but the loop ends when s[i] is '\0'.

        So, the code is correct.

        So, the code is okay.

        Now, what about the case where the string is "123a"?

        The code would process '1', '2', '3', then i=3, s[3] is 'a', so returns -1.

        So, the code is correct.

        Now, the code needs to include the headers. So, the function needs to include <limits.h> for LONG_MAX and LONG_MIN.

        Also, the function uses size_t for indices, so need to include <stddef.h> or <stdio.h>? Well, size_t is from <stddef.h>, but in C, it's included in <stdio.h> as well. But to be safe, perhaps include <stddef.h> and <limits.h>.

        So, the code should include the necessary headers.

        So, the complete code would be:

        #include <limits.h>
        #include <stddef.h>

        int parse_long(const char *s, long *out) {
            if (!s) return -1;
            if (*s == '\0') return -1;

            int sign = 1;
            size_t start = 0;

            if (s[0] == '-') {
                sign = -1;
                start = 1;
            } else if (s[0] == '+') {
                start = 1;
            }

            long value = 0;
            for (size_t i = start; s[i] != '\0'; i++) {
                if (s[i] < '0' || s[i] > '9') {
                    return -1;
                }
                if (value > LONG_MAX / 10) {
                    return -1;
                }
                value = value * 10 + (s[i] - '0');
            }

            if (value > LONG_MAX) {
                return -1;
            }

            *out = sign * value;
            return 0;
        }

        Wait, but what about the case where the string is "-0"?

        Let's see: the code would process the '-', set sign to -1, start at 1. Then, parse '0'. value is 0. Then, after the loop, check if value > LONG_MAX (0 is okay). Then, *out is -0, which is 0. So, correct.

        What about the case where the string is "1234567890123456789" (a 19-digit number)? If the value is larger than LONG_MAX, the code returns -1.

        So, the code seems correct.

        Now, what about the case where the string is "1234567890123456789" and the value is within the range of long?

        For example, if the value is 2147483647, which is LONG_MAX. The code would process it correctly.

        So, the code is okay.

        Now, what about the case where the string is "0123"? It's a valid number, but leading zeros are allowed.

        The code parses it as 0123, which is 123. So, correct.

        So, the code handles leading zeros.

        So, this should cover all the cases.

        Now, check for the case where the string is "-1234567890123456789" (a 19-digit number). The code would parse the digits as 1234567890123456789, then check if it's larger than LONG_MAX. If yes, returns -1.

        So, the code is correct.

        Now, the code also needs to handle the case where the string is empty. The code checks if *s == '\0', returns -1. So, correct.

        What about the case where s is " "? The code returns -1, since it's empty (after checking *s == '\0')? Wait, no. If the string is " ", then *s is ' ', which is not '\0', so the code proceeds.

        So, for example, if the string is " +123", then the code would check s[0] is ' ', which is not a sign. So, start is 0. Then, the loop starts at i=0, s[0] is ' ', which is not a digit, so returns -1.

        So, the code correctly handles invalid characters.

        So, the code should be correct.

        So, the final code includes the necessary headers, and the function as described.
</think>

```c
#include <limits.h>
#include <stddef.h>

int parse_long(const char *s, long *out) {
    if (!s) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    size_t start = 0;

    if (s[0] == '-') {
        sign = -1;
        start = 1;
    } else if (s[0] == '+') {
        start = 1;
    }

    long value = 0;
    for (size_t i = start; s[i] != '\0'; i++) {
        if (s[i] < '0' || s[i] > '9') {
            return -1;
        }
        if (value > LONG_MAX / 10) {
            return -1;
        }
        value = value * 10 + (s[i] - '0');
    }

    if (value > LONG_MAX) {
        return -1;
    }

    *out = sign * value;
    return 0;
}
```