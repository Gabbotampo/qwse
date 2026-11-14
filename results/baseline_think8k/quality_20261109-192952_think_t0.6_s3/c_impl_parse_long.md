<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and returns 0 on success, -1 on error. The function should parse a decimal integer with optional + or - sign, followed by one or more digits. No spaces, the whole string must be consumed. And I can't use strtol or similar functions. Let's think about how to approach this.

First, I need to check the input string. Let's start by checking if the string is NULL or empty. If it's NULL, return -1. If it's empty, also return -1.

Then, check the first character for a sign. If it's '+' or '-', we'll skip it and then check the rest of the string. But the rest must have at least one digit. So, after the sign, there must be digits.

So, the steps would be:

1. Check if s is NULL or empty. If so, return -1.
2. Check for optional sign.
3. Then check that the rest of the string is digits.
4. Convert the digits into a long.
5. Check if the value is within the range of long. If not, return -1.

But how to convert the digits to a long? Let's think. For each digit in the string, we can accumulate the value. For example, for each character in the string after the sign, we can do:

value = value * 10 + (digit - '0')

But we need to make sure that the value doesn't overflow. Wait, but the problem says that if the value is outside the range of long, return -1. So we need to check for that.

But how to handle the overflow? Well, let's think. The long type in C can be 32 or 64 bits, but the problem says to check if the value is outside the range of long. So, for example, if the string represents a number larger than LONG_MAX or smaller than LONG_MIN, then return -1.

But how do I check that? Let's think. Let's assume that the long is 64 bits, but maybe the problem expects the standard C long, which is 32 bits on some systems. Wait, the problem says "value outside the range of long", so we need to check against LONG_MIN and LONG_MAX.

But to do that, we need to know those values. So in the code, we can use the macros from <limits.h>, like LONG_MIN and LONG_MAX. So the function will need to include <limits.h> and <stdlib.h> for the standard headers.

Wait, but the problem says not to use strtol, etc. So we can't use those functions. So we need to manually process the string.

So here's the plan:

First, check for the sign. Then process each digit, accumulating the value. At each step, check if the value is within the range. For example, during the conversion, if the value exceeds LONG_MAX, then return -1.

But how to handle the sign? Let's think. Let's first check the first character. If it's '+' or '-', then we note the sign and proceed. Then, the rest of the string must be digits. So, for example, if the string is "-123", then the sign is '-', and the digits are '123'.

So, the steps:

Check if s is NULL or length 0: return -1.

Check the first character: if it's '+' or '-', then we have a sign. Let's set a sign variable (like 1 for positive, -1 for negative). Then, the rest of the string starts from index 1. Otherwise, the sign is positive, and we start from index 0.

Then, we need to process the digits. Let's loop through each character in the string (starting from the sign position). For each character, check if it's a digit. If not, return -1.

Once we have all the digits, we can convert them into the number. But during conversion, we need to check for overflow.

So, for example, let's say the sign is positive. We start with value = 0. For each digit in the string, we do value = value * 10 + (digit - '0'). But during this process, if the value exceeds LONG_MAX, then return -1.

Wait, but how do we check that? For example, if the current value is 214748364 and the next digit is 7, then 214748364 * 10 is 2147483640, plus 7 is 2147483647, which is LONG_MAX (assuming 32-bit long). But if the next digit is 8, then 214748364 * 10 + 8 is 2147483648 which is larger than LONG_MAX (which is 2147483647), so that's an overflow.

So during the conversion, we need to check if the value exceeds LONG_MAX or is less than LONG_MIN.

So, during the processing of each digit, we can check if the current value is already beyond the maximum possible. For example, if the sign is positive, and during processing, the value exceeds LONG_MAX, then return -1. Similarly for negative.

But how to handle that?

Let me think. Let's assume that the sign is already handled. For example, after checking the sign, the rest of the string is digits. So, the code can be structured as follows:

Initialize value to 0.

For each digit in the string (after the sign):

   temp = value * 10 + (digit - '0')

   if temp is larger than LONG_MAX, then return -1.

   value = temp

Wait, but this is a bit simplistic. Because, for example, if the value is 214748364, and the next digit is 7, then 214748364 * 1,0 + 7 = 2147483647, which is LONG_MAX. But if the next digit is 8, then 214748364 * 10 is 2147483640, plus 8 is 2147483648, which is larger than LONG_MAX. So during each step, we need to check if the value is over the limit.

But how to check that? Let's think. For positive numbers:

If the current value is greater than LONG_MAX / 10, then multiplying by 10 would exceed LONG_MAX. So, for example, if the current value is greater than LONG_MAX / 10, then adding a new digit would cause overflow.

So, during processing each digit, we can check:

if (value > LONG_MAX / 10) then:

   if the next digit is non-zero, then overflow.

   else, if the next digit is zero, then it's okay (since value * 10 would be exactly LONG_MAX, but adding zero would be okay?)

Wait, maybe we can do:

For each digit, we compute the new value as value * 10 + digit. But before that, check if value is larger than LONG_MAX / 10. If so, then if the next digit is non-zero, then it's overflow. If the next digit is zero, then it's okay.

But how to handle that in code.

Alternatively, for each digit, we can check if the current value is greater than LONG_MAX / 10. If yes, then the next digit can't be zero. So, if the next digit is non-zero, then it's overflow. For example, if the current value is 214748364, and the next digit is 7, then 214748364 * 10 is 2147483640, which is less than LONG_MAX (which is 2147483647). So adding 7 gives 2147483647. But if the next digit is 8, then 214748364 * 10 + 8 = 2147483648, which is larger than LONG_MAX. So, during processing, we can check if value > LONG_MAX / 10, then if the next digit is non-zero, overflow.

Similarly, for negative numbers, we can check if the value is less than LONG_MIN / 10, and so on.

But this seems a bit complicated. So perhaps during the processing of each digit, we can check if the current value multiplied by 10 plus the new digit would exceed the maximum or minimum.

But how to do that in code.

Alternatively, after processing all the digits, we can check if the value is within the range. But that's not sufficient, because during processing, the value may have overflowed.

So, for example, if the string is "2147483648", which is 2^31, which is larger than LONG_MAX (assuming 32-bit long), then the code should return -1.

So, the approach is:

After processing all the digits, check if the value is between LONG_MIN and LONG_MAX. But during processing, we need to check for overflow.

But how to do that.

Let me think. Let's say the sign is positive. So we process each digit, and during processing, check whether the value exceeds LONG_MAX. For example, for each digit, we can compute temp = value * 10 + digit. If temp exceeds LONG_MAX, then return -1. But how to compute temp.

But if the value is already LONG_MAX / 10, then multiplying by 10 would be LONG_MAX. So adding a digit (say, 0) would be okay. But if the digit is 1, then it would be over.

So, during processing, for each digit, we can check:

if (value > LONG_MAX / 10) then:

   if the digit is not zero, then overflow.

   else, it's okay.

Wait, but if value is exactly LONG_MAX / 10, and the digit is 0, then the new value is LONG_MAX / 10 * 10 + 0 = LONG_MAX. Which is okay.

So, during processing, for each digit, we can check:

if (value > LONG_MAX / 10) then:

   if (digit > 0) then overflow.

   else, it's okay.

But how to handle that in code.

Alternatively, we can check if value * 10 + digit exceeds LONG_MAX. But in that case, we can compute the value as value * 10 + digit, and check if it's larger than LONG_MAX. But since the value could be large, we need to check that.

But how to do that in code without using strtol.

So, here's a plan:

Initialize value to 0.

For each character in the digits part:

   digit = c - '0'

   if value > LONG_MAX / 10:

       if digit > 0:

           return -1

       else:

           value = value * 10 + digit

   else:

       value = value * 10 + digit

But this is only for positive numbers. Similarly for negative numbers.

Wait, but for negative numbers, the same logic applies but with the sign. So, for example, if the sign is negative, then after processing all digits, we multiply by -1. But during processing, the value is computed as positive, and then multiplied by -1.

So, the steps would be:

Check the sign (positive or negative).

Process the digits into a positive value.

If the sign is negative, then multiply by -1.

Then check if the value is within the long range.

But during processing the digits, we need to check for overflow.

So, for example, for the string "-2147483648", the value is 2147483648, which is larger than LONG_MAX (if long is 32 bits). So the function should return -1.

So, during processing the digits, the code must check for overflow.

So, the code steps:

Check if s is NULL or length 0: return -1.

Check the first character for sign.

Then, process the remaining characters as digits.

So, first, let's get the sign.

Let's have a variable sign = 1.

if the first character is '-', then sign = -1, and start processing from index 1.

else, start processing from index 0.

Then, for each character in the remaining string, check if it is a digit. If not, return -1.

Then, process the digits into a value, checking for overflow.

So, for example:

value = 0

for each c in the digits:

   digit = c - '0'

   if value > LONG_MAX / 10:

       if digit > 0:

           return -1

       else:

           value = value * 10 + digit

   else:

       value = value * 10 + digit

But wait, that's not exactly correct. Because, for example, if the value is exactly LONG_MAX / 10, and the next digit is 0, then the value becomes LONG_MAX, which is okay. But if the digit is 1, then value * 10 + 1 is (LONG_MAX / 10)*10 + 1 = LONG_MAX + 1, which is over.

So, the code would need to check for that.

But how to implement this.

Alternatively, during the processing of each digit, we can check if the current value multiplied by 10 plus the digit exceeds LONG_MAX. But since we can't use the built-in functions, we have to compute it manually.

But that's possible. So for each digit, we can compute:

if (value > LONG_MAX / 10) then:

   if (digit > 0) then overflow.

   else, value = value * 10 + digit

else:

   value = value * 10 + digit

But how to handle the case when value is exactly LONG_MAX / 10 and the digit is 0?

Well, that's allowed. For example, if LONG_MAX is 2147483647, then LONG_MAX / 10 is 214748364. So, if the digit is 7, then 214748364 * 10 + 7 = 2147483647, which is correct.

So, the code for the processing part would be:

for (i = start; i < len; i++) {

   c = s[i];

   if (c < '0' || c > '9') {

       return -1;

   }

   digit = c - '0';

   if (value > LONG_MAX / 10) {

       if (digit > 0) {

           return -1;

       } else {

           value = value * 10 + digit;

       }

   } else {

       value = value * 10 + digit;

   }

}

But wait, what if the value is exactly LONG_MAX / 10 and the digit is 0?

Then, value * 10 + 0 = LONG_MAX, which is correct.

So that's okay.

But what if the value is exactly LONG_MAX / 10 and the digit is 1?

Then, value * 10 + 1 = LONG_MAX + 1, which is over.

So the code returns -1.

So that's correct.

Similarly for negative numbers. For example, if the sign is negative, then after processing the digits, we multiply by -1. But we need to check if the value is within LONG_MIN.

So, after processing the digits, the value is positive. Then, if the sign is negative, multiply by -1. Then check if the value is >= LONG_MIN.

But how to check that.

For example, if the original value is 2147483648 (assuming 32-bit long), then with sign negative, it would be -2147483648. But if the original value is 2147483649, then with sign negative, it would be -2147483649, which is less than LONG_MIN (which is -2147483648). So that's an overflow.

So, during processing, we need to check for the same condition as before but for the negative case.

So, for the negative case:

After processing the digits, the value is positive. So, if the value is larger than LONG_MAX, then it's an overflow. But since we have already checked that during the processing, then the value is <= LONG_MAX. So, when we multiply by -1, the value is between -LONG_MAX and 0. But if the value is exactly LONG_MAX, then multiplying by -1 gives -LONG_MAX, which is acceptable. But if the value is larger than LONG_MAX, then it's an overflow.

Wait, but during the processing of the digits, we already checked that the value is <= LONG_MAX. So, for the negative case, after processing the digits, the value is <= LONG_MAX. So, when multiplied by -1, it's >= -LONG_MAX. So, that's okay. Wait, no. For example, if the original value is 2147483648, then with sign negative, it would be -2147483648, which is LONG_MIN. So that's okay. But if the original value is 2147483649, then multiplied by -1 is -2147483649, which is less than LONG_MIN (assuming LONG_MIN is -2147483648). So that's an overflow.

So, during processing, we have to check that the value is <= LONG_MAX. But how?

Wait, during processing the digits, we already checked for overflow. So the value is <= LONG_MAX. So when we multiply by -1, the value is >= -LONG_MAX.

But if the value is exactly LONG_MAX, then multiplying by -1 gives -LONG_MAX, which is acceptable. But if the value is larger than LONG_MAX, then it's an overflow. But during processing, we have already checked that the value is <= LONG_MAX. So, for the negative case, the value is between 0 and LONG_MAX. So multiplying by -1 gives between -LONG_MAX and 0. So, that's within the range of long.

Wait, but what if the value is exactly LONG_MAX, and the sign is negative. Then, the final value is -LONG_MAX, which is valid. So that's okay.

But what about if the value is 0, and the sign is negative? Then it's 0, which is valid.

So, the code after processing the digits would be:

if (sign == -1) {

   value = -value;

}

Then, check if the value is between LONG_MIN and LONG_MAX.

Wait, but during processing, we have already ensured that the value is between 0 and LONG_MAX (for the positive case). So, when multiplied by -1, it's between -LONG_MAX and 0. Which is within the range of long. So, no need for further checks?

Wait, but what if the value is 0 and the sign is negative? That's -0, which is 0. So that's okay.

But what if the value is 1 and the sign is negative, then it's -1, which is okay.

So, the code after processing the digits and applying the sign would be okay. But what if the value is exactly LONG_MAX and the sign is positive? Then, it's okay. If the sign is negative, then it's -LONG_MAX, which is acceptable.

So, the code can proceed to assign the value to *out, and return 0.

So, the steps for the code:

- Check if s is NULL or length 0: return -1.

- Check the first character for sign.

- Then, process the rest of the string as digits, ensuring that each character is a digit and that the value doesn't overflow.

- After processing, apply the sign.

- Then, check if the value is within the range of long. Wait, but during processing, we already ensured that the value is within the range. So, perhaps no need for that check again?

But wait, let's think. Suppose the string is "2147483648", which is 2^31. If the long is 32 bits, then LONG_MAX is 2147483647. So, the value is 2147483648, which is larger than LONG_MAX. So, during processing, the code should have detected that.

So, during the processing of the digits, the code checks for overflow. For example, when processing the last digit (the '8'):

At that point, the value is 214748364 (assuming the digits are 214748364 and the next digit is 8).

Then, value * 10 is 2147483640. Adding 8 gives 2147483648. Which is larger than LONG_MAX (2147483647). So, during processing, the code would have detected that.

So, the code would return -1.

So, in that case, the code would have already checked for overflow.

Thus, after processing the digits, the value is within the range of long, and applying the sign will also be within the range.

Therefore, the code can proceed to assign *out = value and return 0.

So, putting all this together.

Now, the code:

First, include the necessary headers. We need <limits.h> for LONG_MAX and LONG_MIN, and <stdlib.h> for the standard functions, but since we are not using strtol, etc., maybe not. But the code needs to use the macros from <limits.h>.

So, the function:

#include <limits.h>

int parse_long(const char *s, long *out) {

    if (!s || *s == '\0') {

        return -1;

    }

    int sign = 1;

    if (*s == '-') {

        sign = -1;

        s++;

    } else if (*s == '+') {

        s++;

    }

    // Now, check that the rest of the string is digits.

    long value = 0;

    while (*s != '\0') {

        if (*s < '0' || *s > '9') {

            return -1;

        }

        int digit = *s - '0';

        // Check for overflow

        if (value > LONG_MAX / 10) {

            if (digit > 0) {

                return -1;

            }

        }

        value = value * 10 + digit;

        s++;

    }

    // Apply sign

    value *= sign;

    // Check if value is within the long range

    // Wait, but during processing, we have already ensured that value is within the range.

    // For example, if the sign is positive, then the value is <= LONG_MAX.

    // If the sign is negative, then value is <= LONG_MAX, so multiplying by -1 gives >= -LONG_MAX.

    // So, the value is within the range.

    *out = value;

    return 0;

}

Wait, but what about the case where the value is exactly LONG_MAX and the sign is positive? Then it's okay. If the sign is negative, then it's -LONG_MAX, which is acceptable.

But what if the string is "0"?

Then, the code will process it as value = 0, sign is positive, so value is 0, which is okay.

But what about the case where the string is "0000"?

The code will process it as 0, which is correct.

But what about the case where the string is "123456789012345"?

Assuming that the long is 64 bits, then it's okay. But if it's 32 bits, then it's over.

But the code checks for overflow during processing.

But wait, the code checks for value > LONG_MAX / 10. So, for example, if the value is 214748364 (LONG_MAX / 10 is 2147483647 / 10 = 214748364.7, so LONG_MAX / 10 is 214748364). Then, if the next digit is 7, then value * 10 is 214748364 * 10 = 2147483640, adding 7 gives 2147483647, which is LONG_MAX. So that's okay.

But if the next digit is 8, then value * 10 + 8 = 2147483648, which is larger than LONG_MAX. So the code returns -1.

So, this code seems to handle that case.

But what about when the value is exactly LONG_MAX / 10 and the next digit is 0?

Then, the code proceeds to value = value * 10 + 0 = LONG_MAX, which is okay.

So, the code seems to handle that.

But what about the case where the string is "2147483647" (which is LONG_MAX)? Then, the code processes it correctly.

Now, what about the case where the string is "2147483648" (which is over LONG_MAX)? The code will check during processing. Let's see:

The code processes each digit. Let's say the digits are 2, 1, 4, 7, 4, 8, 3, 6, 4, 8.

Let's walk through the steps.

Initially, value is 0.

First digit is 2: value = 0 * 10 + 2 = 2.

Second digit is 1: 2 * 10 + 1 = 21.

Third digit is 4: 21 * 10 + 4 = 214.

Fourth digit is 7: 214 * 10 +7 = 2147.

Fifth digit is 4: 2147 * 10 +4 = 21474.

Sixth digit is 8: 21474 * 10 +8 = 214748.

Seventh digit is 3: 214748 * 10 +3 = 2147483.

Eighth digit is 6: 2147483 * 10 +6 = 21474836.

Ninth digit is 4: 21474836 * 10 +4 = 214748364.

Tenth digit is 8: value is 214748364. Now, check if value > LONG_MAX / 10.

LONG_MAX is 2147483647. So LONG_MAX / 10 is 214748364.7, so integer division would be 214748364.

So, value is 214748364, which is equal to LONG_MAX / 10. So, the code proceeds to compute value * 10 + 8 = 214748364 * 10 + 8 = 2147483648, which is larger than LONG_MAX. So the code returns -1.

So, that's correct.

But wait, in the code, the check is:

if (value > LONG_MAX / 10) then check digit.

But in this case, value is exactly equal to LONG_MAX / 10, so the code proceeds to compute value * 10 + digit.

Which is 214748364 * 10 + 8 = 2147483648.

But LONG_MAX is 2147483647. So that's over, and the code returns -1.

But how does the code detect that?

Because during the processing, after the digit is added, the value is 2147483648. But the code hasn't checked if that's over LONG_MAX.

Ah, here's a problem. The code currently only checks if value > LONG_MAX / 10. But if value is exactly equal to LONG_MAX / 10, then the code allows the digit to be added, but may exceed LONG_MAX.

So, the code needs to check if value * 10 + digit exceeds LONG_MAX.

But how to do that.

So, the code currently does:

if (value > LONG_MAX / 10) {

   if (digit > 0) return -1;

}

else {

   value = value * 10 + digit;

}

But what if value is equal to LONG_MAX / 10, and the digit is 7? Then value * 10 + 7 = (LONG_MAX / 10) * 10 + 7 = LONG_MAX + 7, which is over.

But the code allows that.

So, the code is missing that check. So, the code needs to check whether the new value is over LONG_MAX.

So, the code should check for:

if (value > LONG_MAX / 10) {

   if (digit > 0) return -1;

} else if (value == LONG_MAX / 10) {

   if (digit > (LONG_MAX % 10)) return -1;

}

But how to compute that.

Alternatively, the code can check whether value * 10 + digit exceeds LONG_MAX.

But how to do that without using multiplication that may overflow.

But since the code is in C, and the value is a long, then the code can compute value * 10 + digit and compare with LONG_MAX.

But if value is already LONG_MAX / 10, then value * 10 is LONG_MAX, and adding digit (up to 9) may make it exceed LONG_MAX.

So, the code should check for that.

So, the code can be modified as follows:

for each digit:

digit = c - '0'

if (value > LONG_MAX / 10) {

   if (digit > 0) return -1;

   else {

       value = value * 10 + digit;

   }

} else if (value == LONG_MAX / 10) {

   if (digit > (LONG_MAX % 10)) {

       return -1;

   }

   value = value * 10 + digit;

} else {

   value = value * 10 + digit;

}

But how to compute LONG_MAX % 10.

LONG_MAX is 2147483647 for 32-bit. So 2147483647 % 10 is 7.

So, if value is LONG_MAX / 10 (214748364), and the digit is 7, then 214748364 * 10 +7 = 2147483647, which is okay. But if digit is 8, then it's 2147483648, which is over.

So, the code needs to check if the digit is greater than (LONG_MAX % 10) when value is exactly LONG_MAX / 10.

So, in code:

long temp = value * 10 + digit;

if (temp > LONG_MAX) return -1;

But how to compute that. Because value * 10 + digit may overflow.

But in C, the temp is computed as a long, so if the value is 214748364 and digit is 8, then temp is 214748364 * 10 + 8 = 2147483648, which is larger than LONG_MAX (2147483647). So, the code should return -1.

But how to compute temp in code.

So, the code can be modified as:

for each digit:

digit = c - '0'

if (value > LONG_MAX / 10) {

   if (digit > 0) {

       return -1;

   } else {

       value = value * 10 + digit;

   }

} else {

   // Compute temp = value * 10 + digit

   // Check if temp exceeds LONG_MAX

   long temp = value * 10 + digit;

   if (temp > LONG_MAX) {

       return -1;

   }

   value = temp;

}

But this way, even if value is exactly LONG_MAX / 10, and the digit is 7, then temp is 214748364 * 10 + 7 = 2147483647, which is okay. If digit is 8, then temp is 2147483648, which is larger than LONG_MAX, so returns -1.

So, this code handles all cases.

So, the code for the processing loop should be:

long value = 0;

while (*s != '\0') {

    if (*s < '0' || *s > '9') {

        return -1;

    }

    int digit = *s - '0';

    if (value > LONG_MAX / 10) {

        if (digit > 0) {

            return -1;

        }

    } else {

        long temp = value * 10 + digit;

        if (temp > LONG_MAX) {

            return -1;

        }

        value = temp;

    }

    s++;

}

So, this would handle all cases.

But what about when value is exactly LONG_MAX / 10 and digit is 0?

Then, temp = value * 10 + 0 = LONG_MAX, which is okay.

So, this code seems to handle that.

So, the code now includes this check.

Thus, the updated function would be:

#include <limits.h>

int parse_long(const char *s, long *out) {

    if (!s || *s == '\0') {

        return -1;

    }

    int sign = 1;

    if (*s == '-') {

        sign = -1;

        s++;

    } else if (*s == '+') {

        s++;

    }

    long value = 0;

    while (*s != '\0') {

        if (*s < '0' || *s > '9') {

            return -1;

        }

        int digit = *s - '0';

        if (value > LONG_MAX / 10) {

            if (digit > 0) {

                return -1;

            }

        } else {

            long temp = value * 10 + digit;

            if (temp > LONG_MAX) {

                return -1;

            }

            value = temp;

        }

        s++;

    }

    value *= sign;

    *out = value;

    return 0;

}

But wait, what about the case where the value is negative?

For example, the string is "-123456789012345" which is a large negative number. But the code processes the digits as positive, then multiplies by -1.

But during processing, the code checks if the value is within the LONG_MAX. So, for example, if the value is 123456789012345, which is larger than LONG_MAX, then the code returns -1.

So, this code should handle that.

But what about the case where the value is negative and the sign is applied?

For example, the string is "-2147483648", which is -LONG_MIN (assuming 32-bit long). So, the code processes the digits as 2147483648, which is larger than LONG_MAX (2147483647), so the code returns -1.

But that's correct because -2147483648 is the minimum value for a 32-bit long. So the code should return 0 in that case.

Wait, no. Let's think: the code processes the digits as 2147483648. But during processing:

value starts as 0.

Let's say the digits are 2, 1, 4, 7, 4, 8, 3, 6, 4, 8.

The code processes each digit. Let's see:

At the end, the value is 2147483648, which is larger than LONG_MAX (2147483647). So during processing, the code would check:

value = 214748364 (after processing first 9 digits), then the next digit is 8.

So, temp = value * 10 + 8 = 214748364 * 10 + 8 = 2147483648, which is larger than LONG_MAX (214748