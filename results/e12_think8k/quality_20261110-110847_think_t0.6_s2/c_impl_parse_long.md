<think>
Okay, I need to write a C function called parse_long that takes a string and returns 0 on success, -1 on error. The function should parse a decimal integer with optional '+' or '-', followed by one or more digits. And it should not use strtol or similar functions. Let's think about how to approach this.

First, check if the input string is NULL or empty. If s is NULL, return -1. If the string is empty, also return -1. Then, check the first character for a sign. If it's '+' or '-', we'll skip it and process the rest. Then, we need to process digits. Each digit must be part of the number. Also, we need to check that all characters are digits and that the number is within the range of long.

But how to handle the digits? For each character in the string, after the sign, we need to check if it's a digit. Also, we need to accumulate the value. For example, if the string is "123", we process each digit, multiply the current value by 10, add the digit, and so on.

But since long can be up to 2^63-1 (assuming 64-bit), we need to check if the number exceeds that. So, during processing, we need to track if the value is too big.

Let me outline the steps:

1. Check if s is NULL or length 0. Return -1.
2. Check the first character for sign. If it's '+' or '-', move to the next character. Also, check that there's at least one digit after the sign.
3. Process each digit in the string. For each digit, convert it to a value (e.g., '5' becomes 5).
4. Multiply the current value by 10 and add the digit. But during this process, check if the value exceeds the maximum long value.
5. If any character is not a digit, return -1.
6. After processing all digits, check if the value is within the long range. Also, check for overflow.

But how to handle the sign? Let's see. After the sign, we process the digits. So, if the sign is '-', we multiply the result by -1 after processing the digits.

Now, for the maximum value of long. Let's assume that long is 64 bits. The maximum value is LONG_MAX, which is 9223372036854775807. So, during processing, if the value exceeds this, return -1.

So, during processing, for each digit, we need to check if the current value is already beyond the max when multiplied by 10 and added the next digit.

Let me think about the steps in code:

Initialize a variable 'result' to 0. Then, for each character in the string (after sign):

- Check if the current character is a digit. If not, return -1.
- Convert the character to a digit (c - '0').
- Check if result > (LONG_MAX - digit) / 10. If yes, overflow.
- result = result * 10 + digit.

But we also need to handle the sign. So, after processing the digits, if the sign was '-', multiply by -1.

But also, need to check if the number is within the range of long. For example, if the number is larger than LONG_MAX, return -1.

So, first, check for sign, then process the digits, then apply the sign.

Now, what about the case where the string is "0"? That's valid. Also, "123" is valid.

Now, code outline:

Function parse_long:

- Check if s is NULL: return -1.
- Check if length of s is 0: return -.
- Check for sign:
   if s[0] is '+' or '-', then start from index 1, and check that there are digits after.
- Then, process each character from that index onward.
- For each character, check if it's a digit. If not, return -1.
- For each digit, compute the value and check for overflow.
- After processing all digits, check if the value is within range.
- If all good, store in out and return 0.
- Else, return -1.

Now, how to handle the overflow?

Let's assume that the maximum value for long is LONG_MAX. So, during processing, if the current result is greater than (LONG_MAX - digit) / 10, then multiplying by 10 and adding digit would overflow.

But also, for negative numbers, we need to check if the value is less than LONG_MIN.

Wait, but the function is supposed to handle numbers that are within the range of long. So, for example, if the input is "-9223372036854775808" (which is -LONG_MAX - 1), then it's out of range. So, we need to check for that.

But since the function is supposed to return -1 on value outside the range of long, we need to check that.

So, for the sign, after processing the digits, we have a value. If the sign is '-', then the value is -result. So, we need to check if the result (before sign) is larger than LONG_MAX, then the value would be -result, which would be less than LONG_MIN. So, the check for overflow would be:

if the sign is '-', then after processing digits, check if result > LONG_MAX, then it's out of range.

Similarly, if the sign is '+', then check if result > LONG_MAX.

So, the code steps:

Initialize result = 0.

for each character in the digits part:

   if (current char is not a digit) return -1.

   digit = c - '0'

   if result > (LONG_MAX - digit) / 10:

       return -1

   result = result * 10 + digit

After processing all digits:

if sign is '-', then value = -result.

Check if value is less than LONG_MIN.

But how do we check that?

For example, if the result is 9223372036854775808, then with sign '-', it's -9223372036854775808, which is less than LONG_MIN (which is -9223372036854775808). So, that's exactly the value of LONG_MIN. So, if the result is 9223372036854775808, then with sign '-', it's exactly LONG_MIN. So, that's okay.

But if the result is 9223372036854775809, then with sign '-', it's -9223372036854775809, which is less than LONG_MIN. So, that's invalid.

So, the code needs to check for overflow in both positive and negative directions.

But how to do that?

Let me think: the maximum value for a long is LONG_MAX. The minimum is LONG_MIN.

So, during processing, after the digits are processed, if the sign is positive, check if result > LONG_MAX. If so, return -1.

If the sign is negative, check if result > (LONG_MAX - sign) ?

Wait, for example, if the sign is '-', then the value is -result. So, to have -result < LONG_MIN, which is -LONG_MAX, then result > LONG_MAX.

So, for the negative case, if the result is greater than LONG_MAX, then the value is -result, which is less than LONG_MIN. So, that's invalid.

So, in code:

after processing digits, if sign is positive:

if result > LONG_MAX: return -1

if sign is negative:

if result > LONG_MAX: return -1

Wait, because in both cases, the value is either result or -result. So, for the value to be within long range, result must be <= LONG_MAX and >= LONG_MIN.

But for the negative case, the value is -result. So, -result >= LONG_MIN => result <= -LONG_MIN.

But since LONG_MIN is -LONG_MAX, then -result >= -LONG_MAX => result <= LONG_MAX.

So, if the sign is negative and result is greater than LONG_MAX, then -result < LONG_MIN, which is invalid.

Thus, in both cases, after processing digits, the result must be <= LONG_MAX and >= 0 (if sign is positive), or >= 0 (if sign is negative, then result must be <= LONG_MAX).

Wait, maybe it's easier to check:

if sign is positive, check if result > LONG_MAX.

if sign is negative, check if result > LONG_MAX (since -result would be less than LONG_MIN).

So, in both cases, if the result is > LONG_MAX, then it's invalid.

But also, if the sign is negative and the result is less than 0, but that's not possible since the digits are processed as positive numbers. So, after processing digits, result is positive.

So, the code can proceed as follows:

after processing digits, check if result > LONG_MAX. If yes, return -1.

Also, check if the sign is negative, then the value is -result. So, if the result is 0, then the value is 0.

So, the code steps:

Once the digits are processed, check if result > LONG_MAX. If yes, return -1.

Else, apply the sign.

So, the code:

long value = result;

if (sign is '-') value = -value;

if (value < LONG_MIN || value > LONG_MAX) return -1;

But how do we check that?

But in the processing of digits, we already checked that result is <= LONG_MAX. So, if sign is '-', then value is -result. So, if result is <= LONG_MAX, then -result >= -LONG_MAX. So, value is between -LONG_MAX and LONG_MAX.

Thus, the check for overflow during processing digits is sufficient.

Wait, but what if the result is exactly LONG_MAX, and the sign is '-', then the value is -LONG_MAX, which is within the range. So, that's okay.

So, the code for checking overflow during processing digits is sufficient.

So, the code steps:

Check for sign.

Check for digits.

For each digit, check if result * 10 + digit would overflow.

Now, how to check that?

For example, during processing, after each step, we need to check if the current result is such that multiplying by 10 and adding the next digit would exceed the maximum long.

So, for each digit:

if (result > (LONG_MAX - digit) / 10) then overflow.

But what if (LONG_MAX - digit) is negative? For example, if digit is 9, and LONG_MAX is 9223372036854775807.

LONG_MAX - digit is 9223372036854775807 - 9 = 9223372036854775798.

So, (LONG_MAX - digit) / 10 is 9223372036854775798 / 10 = 922337203685477579.8, which is 922337203685477579.

So, if the current result is greater than that, then multiplying by 10 and adding digit would exceed LONG_MAX.

So, during processing, for each digit, check if result > (LONG_MAX - digit) / 10. If yes, return -1.

But also, we need to check if the result is such that when multiplied by 10 and added the digit, it would exceed LONG_MAX.

But how to compute that?

So, for each step:

digit = current character (0-9)

if result > (LONG_MAX - digit) / 10:

   overflow.

But since (LONG_MAX - digit) could be negative, for example, if digit is 10 (but digits are 0-9), so that's not possible.

So, during processing, for each digit, we check if result * 10 + digit exceeds LONG_MAX.

But how to do that without using strtol?

So, in code:

We can compute:

if (result > (LONG_MAX - digit) / 10) then overflow.

But for the case where (LONG_MAX - digit) is negative, but since digit is between 0 and 9, and LONG_MAX is positive, (LONG_MAX - digit) is positive. So, (LONG_MAX - digit) / 10 is positive.

So, the check is safe.

Now, code steps:

We need to process the digits. So, after the sign, we have a pointer to the first digit.

Loop through each character in the string:

for (i = start; i < len; i++) {

   c = s[i];

   if (c < '0' || c > '9') return -1;

   digit = c - '0';

   if (result > (LONG_MAX - digit) / 10) return -1;

   result = result * 10 + digit;

}

But also, after processing all digits, we need to check that all characters were digits.

So, after processing, if the entire string is consumed, then proceed.

So, the code needs to check that after the sign, all characters are digits, and the entire string is processed.

So, the code outline:

parse_long(const char *s, long *out) {

   if (s == NULL) return -1;

   size_t len = strlen(s);

   if (len == 0) return -1;

   int sign = 1;

   size_t i = 0;

   if (s[0] == '-' || s[0] == '+') {

      sign = (s[0] == '-') ? -1 : 1;

      i = 1;

   }

   // Now, check that the rest of the string is digits and process them

   long result = 0;

   for (size_t j = i; j < len; j++) {

      char c = s[j];

      if (c < '0' || c > '9') {

         return -1;

      }

      int digit = c - '0';

      // check for overflow

      if (result > (LONG_MAX - digit) / 10) {

         return -1;

      }

      result = result * 10 + digit;

   }

   // after processing all digits, check if there are any digits

   if (i == len) { // no digits after sign

      return -1;

   }

   // apply sign

   long value = result * sign;

   // check if value is within long range

   // since result is <= LONG_MAX, and sign is 1 or -1, value is within range.

   // Wait, no. For example, if result is LONG_MAX and sign is 1, value is LONG_MAX, which is okay.

   // If sign is -1, value is -LONG_MAX, which is okay.

   // But what if the result is LONG_MAX and sign is 1? that's okay.

   // So, the code is okay.

   *out = value;

   return 0;

}

Wait, but what about the case where the string is "-123" (valid), and the code processes the digits. The code would process the digits starting from index 1, which is '1', then '2', then '3'.

But what if the string is "+" followed by digits? Like "+123" is valid.

So, the code handles that.

But what about the case where the string is "0"? The code would process i=0, since sign is 1 (since s[0] is '0' which is not '+' or '-'. So, the code would process the digits (only one digit). Then, after processing, i is 0, len is 1. So, i == len is 0 == 1? No. So, the code proceeds. Then, value is 0 * 1 = 0, which is correct.

Now, the code checks for i == len after processing digits. Wait, in the code above, after processing the digits, the code checks if i == len. Wait, no. The code has a loop from j = i to j < len. So, after the loop, j is len. So, if the code processed all digits, then the loop is done. But the code checks if i == len? No. Wait, in the code:

Initially, i is 0 (if no sign) or 1 (if sign). Then, the loop runs from j = i to j < len. So, the loop will process all characters from i to len-1. After processing, the loop is done. So, the code must check that the entire string is processed. For example, if the string is "+12", then i=1, len is 3. The loop runs j from 1 to 2 (since j < 3). So, after processing, j is 3. The code checks if i == len? No. So, the code needs to check that after processing, the entire string was consumed. For example, if the string is "+12", then the loop processes j=1, 2. So, after processing, the code should have processed all characters. So, the code needs to check that i (the starting index after sign) is such that all characters are processed. So, in the code, after processing the digits, the code must check that the entire string was processed. How?

The loop runs from j = i to j < len. So, the loop processes all characters starting from i to the end. So, after the loop, the code has processed all characters. So, the code should not have any characters left. But, for example, if the string is "12a", then during the loop, j=0, 1. Then, when j=2, the code checks if s[j] is a digit. If not, returns -1.

So, the code checks for each character in the loop. So, the code will process all digits and return -1 if any character is not a digit. So, the code does not need to check if the entire string is consumed, because the loop will process all characters up to len-1, and if any character is not a digit, return -1.

Wait, for example, if the string is "12a", then the loop will process j=0, 1 (digits). Then j=2, which is 'a', which is not a digit. So, returns -1. So, the code is correct.

But what about the case where the string is "123" (no sign)? Then, the code processes j=0, 1, 2. All digits. Then, returns 0.

But in the code, after processing, the code checks if i == len? No. Because in this case, i is 0, len is 3. So, after processing, j runs from 0 to 2 (len=3, j < len). So, the code processes all digits.

So, the code is correct.

But what about the case where the string is "+"? Then, i=1, len is 1. The loop runs j from i=1 to j < len (1). So, j starts at 1, which is >= len (1). So, the loop is not entered. Then, the code checks if i == len? i is 1, len is 1. So, i == len is true. So, returns -1. Which is correct, because the string is "+" which is invalid (no digits).

So, the code should have a check after the loop to see if there were any digits processed. For example, if the sign is present but no digits follow.

So, the code after processing the digits must check that at least one digit was processed. So, in the code:

after the loop, check if i == len. If i == len, then there were no digits. So, return -1.

So, the code needs to check that after the sign, there is at least one digit.

So, the code should have:

after the loop:

if (i == len) return -1;

So, in the code:

after processing the digits, check if i == len (i is the starting index for digits). For example, if the string is "+", then i is 1, len is 1. So, i == len is true. So, returns -1.

So, the code should have that check.

So, the code:

parse_long(const char *s, long *out) {

   if (s == NULL) return -1;

   size_t len = strlen(s);

   if (len == 0) return -1;

   int sign = 1;

   size_t i = 0;

   if (s[0] == '-' || s[0] == '+') {

      sign = (s[0] == '-') ? -1 : 1;

      i = 1;

   }

   long result = 0;

   for (size_t j = i; j < len; j++) {

      char c = s[j];

      if (c < '0' || c > '9') {

         return -1;

      }

      int digit = c - '0';

      if (result > (LONG_MAX - digit) / 10) {

         return -1;

      }

      result = result * 10 + digit;

   }

   if (i == len) {

      return -1;

   }

   long value = result * sign;

   *out = value;

   return 0;

}

But wait, in the code, the loop runs from j = i to j < len. So, after processing, if the string is "123", then i is 0, len is 3. The loop runs for j=0, 1, 2. So, after the loop, i is 0, len is 3. So, i != len. So, the code proceeds. So, the check i == len is correct.

But in the case where the string is "+", i is 1, len is 1. So, i == len is true. So, returns -1.

So, that check is correct.

Now, what about the case where the string is "0"? i is 0, len is 1. The loop runs for j=0. The code processes the '0' digit. Then, i is 0, len is 1. i != len, so the code proceeds. So, returns 0.

Now, check for overflow. For example, if the string is "9223372036854775808" (which is 1 more than LONG_MAX). The code will process each digit. Let's see:

result starts at 0.

Each digit is processed. For example, when processing the last digit (8), the code checks if result > (LONG_MAX - 8)/10. If the result before processing the last digit is LONG_MAX - 8, then (LONG_MAX - 8)/10 is (LONG_MAX - 8)/10. So, if result is LONG_MAX - 8, then result * 10 + 8 = LONG_MAX. So, that's okay.

But if the string is "9223372036854775809", then during processing, when the last digit is 9:

result is 9223372036854775808 (assuming previous steps), then (LONG_MAX - 9)/10 is (9223372036854775807 - 9)/10 = 9223372036854775798/10 = 922337203685477579.8. So, if result is 9223372036854775808, which is larger than that, then returns -1.

So, code correctly returns -1.

Now, the code also needs to handle the case where the string is "-9223372036854775808", which is equal to LONG_MIN. So, the code processes the digits as 9223372036854775808, then applies the sign. So, value is -9223372036854775808, which is within the range.

Now, the code for checking overflow during processing is correct.

Now, what about the case where the string is "12345678901234567890" (which is 20 digits). For a 64-bit long, the maximum is 9223372036854775807. So, the code will process the digits and check for overflow.

So, the code should return -1 for that string.

Now, what about the case where the string is "1234567890123456789" (19 digits). The code will process it correctly.

Now, the code uses the LONG_MAX value. But in C, the headers need to include <limits.h> for LONG_MAX.

So, the code needs to include the headers.

The function needs to include headers for strlen, etc. So, the code will need to include <string.h> for strlen, and <limits.h> for LONG_MAX.

So, the code:

#include <string.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    size_t len = strlen(s);
    if (len == 0) return -1;
    int sign = 1;
    size_t i = 0;
    if (s[0] == '-' || s[0] == '+') {
        sign = (s[0] == '-') ? -1 : 1;
        i = 1;
    }
    long result = 0;
    for (size_t j = i; j < len; j++) {
        char c = s[j];
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        if (result > (LONG_MAX - digit) / 10) {
            return -1;
        }
        result = result * 10 + digit;
    }
    if (i == len) {
        return -1;
    }
    long value = result * sign;
    *out = value;
    return 0;
}

Wait, but what about the case where the string is "0"? The code will process it, and return 0.

Now, check for the case where the string is "0000". The code will process each '0' as digit, and result will be 0. Then, value is 0. So, correct.

Now, what about the case where the string is "12345678901234567890" (which is 20 digits). The code processes each digit. Let's see:

For the first 18 digits, the result is 922337203685477580 (assuming). Then, the next digit is 9. So, the code checks if result > (LONG_MAX - 9)/10. For LONG_MAX being 9223372036854775807, (LONG_MAX -9)/10 is (9223372036854775807 -9)/10 = 9223372036854775798/10 = 922337203685477579.8. So, if the result is 922337203685477580, then result is 922337203685477580 > 922337203685477579.8 → returns -1.

So, the code correctly returns -1 for that case.

Now, the code seems correct.

Now, the code needs to include <string.h> and <limits.h>.

So, the final code is as written.
</think>

```c
#include <string.h>
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    size_t len = strlen(s);
    if (len == 0) return -1;
    int sign = 1;
    size_t i = 0;
    if (s[0] == '-' || s[0] == '+') {
        sign = (s[0] == '-') ? -1 : 1;
        i = 1;
    }
    long result = 0;
    for (size_t j = i; j < len; j++) {
        char c = s[j];
        if (c < '0' || c > '9') {
            return -1;
        }
        int digit = c - '0';
        if (result > (LONG_MAX - digit) / 10) {
            return -1;
        }
        result = result * 10 + digit;
    }
    if (i == len) {
        return -1;
    }
    long value = result * sign;
    *out = value;
    return 0;
}
```