<think>
Okay, I need to write a C function called parse_long that takes a string and returns 0 on success, -1 on error. The function should parse a decimal integer, optional '+' or '-', followed by one or more digits. No spaces, whole string must be consumed. And I can't use strtol or similar functions. Let's think about how to do this.

First, I need to check the input string. Let's start by checking if the string is NULL or empty. If it's NULL, return -1. If it's empty, also return -1.

Then, check for the optional sign. So the first character could be '+' or '-'. If it is, we'll note that and move to the next character. But if there's no sign, we just proceed.

Next, we need to process the digits. Each character must be a digit. Also, we need to collect the digits and convert them into a long. But we have to check if the value is within the range of long. Oh right, the function should return -1 if the value is outside the range of long.

So, for each digit, we can accumulate the value. Let's think about the steps:

1. Check for sign. If there's a sign, we'll handle it and then check the rest of the string.

2. Then, check that there are at least one digit. So, after the sign, there must be at least one digit. So, if the string is just '+' or '-', it's invalid.

3. For each digit, we can build the number. Let's say we have a variable 'value' that starts at 0. For each digit, we multiply by 10 and add the digit. But we need to check for overflow. For example, if the value exceeds LONG_MAX, then it's an error.

Wait, but how do I check for overflow without using strtol? Let's think. The maximum value for a long is LONG_MAX, which is defined in <limits.h>. So during processing each digit, we need to check if adding the next digit would cause the value to exceed LONG_MAX.

So, for example, if the current value is (LONG_MAX - digit) / 10, then multiplying by 10 and adding the digit would be okay. Otherwise, it's overflow.

But how to handle that? Let's think:

We can have a loop that processes each character. For each step, we check if the current character is a digit. If not, return error.

So, let's outline the steps:

- Check if s is NULL or empty. Return -1.

- Check if the first character is '+' or '-'. If so, note the sign and move to the next character. If there's no sign, proceed.

- Then, check that there's at least one digit. So, if after the sign, there are zero digits, return error.

- For each digit, process it:

   - Convert the character to its numeric value (e.g., '5' becomes 5).

   - Multiply the current value by 10 and add the digit. But check if this would overflow.

   - If overflow occurs, return -1.

- After processing all digits, apply the sign to the value.

- Then, check if the value is within the range of long. Wait, but during processing, we already checked for overflow, so maybe that's handled.

Wait, for example, if the number is 123456789012345, which is larger than LONG_MAX (which is 2^63-1 for signed long). So during processing, we need to check if the value exceeds LONG_MAX.

But how to do that? Let's think about the steps.

Let me think: the value starts at 0. For each digit, we do value = value * 10 + digit. But if the value is already larger than LONG_MAX / 10, then multiplying by 10 would make it exceed LONG_MAX. So, for example, if the current value is (LONG_MAX / 10) and the next digit is 5, then value * 10 would be LONG_MAX, which is okay. But if the next digit is 6, then value *10 +6 would be larger than LONG_MAX.

So during each step, we can check if value > LONG_MAX / 10. If yes, then adding the next digit would cause overflow. So, for example, if the current value is greater than LONG_MAX / 10, then we have to check if the next digit is non-zero. Because if the next digit is zero, then value *10 would be exactly LONG_MAX, which is okay. Wait, no. For example, if value is 100000000000000 (assuming LONG_MAX is 999999999999999), then multiplying by 10 would be 1000000000000000, which is larger than LONG_MAX. So, if the current value is greater than LONG_MAX / 10, then multiplying by 10 and adding any digit (even 0) would be over.

So, during processing, for each step, we check:

if (value > LONG_MAX / 10) then:

   if the next digit is not zero, then overflow.

   else, the value would be value * 10, which is LONG_MAX if value is LONG_MAX / 10.

Wait, for example, if value is (LONG_MAX / 10), and the next digit is 0, then value *10 + 0 = value * 10 = (LONG_MAX / 10) * 10 = LONG_MAX, which is okay. But if the next digit is 1, then (LONG_MAX /10)*10 +1 = LONG_MAX +1, which is over.

So, during processing, for each digit:

We need to check if value > LONG_MAX / 10. If yes, then check if the next digit is non-zero. If it is, then overflow. Also, if the value is exactly LONG_MAX /10, and the next digit is 0, then it's okay. But if the next digit is more than 0, then overflow.

So, in code, for each digit:

if (value > LONG_MAX / 10) {

   if (digit > 0) {

      return -1;

   }

}

But wait, what about the case where the value is exactly LONG_MAX /10, and the next digit is 0? Then, value *10 +0 = LONG_MAX, which is okay. So, in that case, it's allowed.

So, the check is:

if (value > LONG_MAX / 10) {

   if (digit > 0) then overflow.

}

But also, if the value is exactly LONG_MAX /10, and the next digit is 0, then it's okay.

But what if the value is (LONG_MAX / 10) and the next digit is 0? Then the value becomes (LONG_MAX /10)*10 +0 = LONG_MAX. Which is allowed.

So, the code can be:

for each digit in the string:

   if (value > LONG_MAX / 10) {

      if (digit > 0) {

         return -1;

      }

   }

   value = value * 10 + digit;

But also, we need to check for underflow? Well, since the input is a decimal number, and the sign is handled, maybe not. For example, if the number is negative, then we can check if the value is less than LONG_MIN.

Wait, but the function is supposed to return -1 if the value is outside the range of long. So, after processing the digits, we need to check if the value is within the range of long. For example, if the number is positive, then check if it's <= LONG_MAX. If it's negative, check if it's >= LONG_MIN.

But during processing, we check for overflow. For example, for positive numbers, during processing, we check if the value exceeds LONG_MAX. For negative numbers, we have to check if the value is less than LONG_MIN.

But how to handle that?

Let me think. Let's say the sign is negative. Then, after processing the digits, we multiply the value by -1. So, during processing, we need to check if the value is greater than LONG_MAX / 10. But for the case of negative numbers, the value is the absolute value. So, for example, if the number is -LONG_MIN, then the absolute value is LONG_MIN. So during processing, the code would check if the value is greater than LONG_MAX / 10. But for the negative case, the actual value would be -value, which needs to be >= LONG_MIN.

So, perhaps during processing, the code should check for overflow in the positive direction, and then apply the sign. Then, after that, check if the value is within the range of long.

Wait, but the function must return -1 if the value is outside the range of long. So, for example, if the number is 10000000000000000 (which is larger than LONG_MAX), then it's invalid.

So, during processing, we can check for overflow. For example, during the processing of digits, we check if the value would exceed LONG_MAX. But how?

Let me think again. Let's assume that the sign is handled first. So, for example, the code will first check if the first character is '+' or '-', and then process the digits. Then, after processing the digits, the value is multiplied by the sign.

So, during processing, the code will process the digits as a positive number. Then, after that, if the sign is negative, the value is negated.

So, during processing, the code must check if the digits form a number that, when multiplied by the sign, is within the range of long.

So, for example, if the sign is positive, then the value must be <= LONG_MAX. If the sign is negative, the value must be >= LONG_MIN (since multiplying by -1 would make it <= -LONG_MIN, which is the minimum value for a long).

Wait, no. For example, LONG_MIN is -2^63. So, if the number is -LONG_MIN, then it's 2^63, which is larger than LONG_MAX (assuming long is 64 bits). So, that would be an error.

So, during processing, the code must check if the digits form a number that, after applying the sign, is within the range of long.

So, perhaps during processing, the code can check if the digits are in the range [0, LONG_MAX], and then apply the sign. Then, check if the resulting value is within [LONG_MIN, LONG_MAX].

But how to do that?

Let me think. Let's say the sign is positive. Then the value is the digits. So, during processing, the code must check that the digits form a number <= LONG_MAX.

If the sign is negative, then the value is -digits. So, the digits must be >= LONG_MIN (since -digits <= LONG_MAX, but -digits can be as low as -LONG_MAX. Wait, no. For example, if the digits are 2^63, then the value is -2^63, which is LONG_MIN. So, the digits must be <= LONG_MAX (since the sign is negative, the value would be -digits. So, to get a value >= LONG_MIN, digits must be <= LONG_MAX. Wait, no: if digits is 2^63, then -digits is -2^63, which is LONG_MIN. So, the digits can be up to LONG_MAX, and the value would be -LONG_MAX, which is allowed.

So, perhaps during processing, the code must check that the digits form a number that is <= LONG_MAX (for positive sign) or >= LONG_MIN (for negative sign). Wait, no. For example, if the sign is negative and the digits form a number that is larger than LONG_MAX, then the value would be -digits, which is less than -LONG_MAX, which is less than LONG_MIN. So that's invalid.

So, for example, if the digits form a number that is larger than LONG_MAX, then the value is -digits, which is less than -LONG_MAX, which is outside the range of long. So that's an error.

So, during processing, the code needs to check whether the digits form a number that is within [0, LONG_MAX] (for positive sign) or [0, LONG_MAX] (for negative sign, since digits can be up to LONG_MAX, and the value would be -digits, which is >= LONG_MIN if digits <= LONG_MAX).

Wait, for example, if the sign is negative and the digits are 1, then the value is -1, which is within the range. If digits are 2^63, then the value is -2^63, which is LONG_MIN. So, the digits can be up to LONG_MAX, and the value is -digits, which is >= LONG_MIN. So, in that case, the digits must be <= LONG_MAX. So, during processing, the code must check that the digits form a number that is <= LONG_MAX, regardless of the sign. Because if the digits are more than LONG_MAX, then the value would be either more than LONG_MAX (if sign is positive) or less than LONG_MIN (if sign is negative).

So, during processing, the code must check that the digits form a number that is <= LONG_MAX. So, during processing, the code will check for overflow in the positive direction. Once that is done, the sign is applied. Then, the value is within the range of long.

But how to check that during processing. Let's think again.

Let me think of the code steps:

Initialize value = 0.

for each character in the digits:

   if the current character is not a digit, return -1.

   digit = c - '0'

   if (value > LONG_MAX / 10) {

      if (digit > 0) return -1

   }

   value = value * 10 + digit;

So, after processing all digits, the value is the number (positive). Then, if the sign is negative, multiply by -1.

But then, after that, check if the value is within the range of long. For example, if the sign is negative, and the value is -digits, which is <= LONG_MIN?

No, because digits can be up to LONG_MAX. So, -digits can be as low as -LONG_MAX, which is LONG_MIN. So, if the digits are exactly LONG_MAX, then the value is -LONG_MAX, which is valid.

But what if the digits are more than LONG_MAX? For example, if the digits are LONG_MAX +1, then the value is - (LONG_MAX +1), which is less than LONG_MIN. So, that's an error.

So, during processing, the code must check that the digits form a number that is <= LONG_MAX. So, the code must check that during processing.

But how to do that? Because the code is processing the digits as a positive number, and then applying the sign. So, the code must ensure that the digits form a number that is <= LONG_MAX.

So, during the processing of the digits, the code must check for overflow. For example, if the digits are more than LONG_MAX, then the code returns -1.

But how to check that during processing?

So, during the processing of each digit, the code checks whether the current value is greater than LONG_MAX / 10. If yes, then the next digit must be 0 to avoid overflow. Otherwise, it's an overflow.

But that's for the case where the digits form a number that is larger than LONG_MAX.

So, the code for processing digits would be:

long value = 0;

for (each character in digits) {

   if (c is not a digit) return -1;

   digit = c - '0';

   if (value > LONG_MAX / 10) {

      if (digit > 0) return -1;

   }

   value = value * 10 + digit;

}

So, after processing all digits, the value is the positive number. Then, apply the sign.

So, after that, if the sign is negative, the value is -value. Then, check if that is within the range of long.

Wait, but the code already ensured that the digits are <= LONG_MAX. So, the value is <= LONG_MAX. So, applying the sign (negative) would make it >= -LONG_MAX. Which is within the range of long.

Wait, but what if the digits are exactly LONG_MAX, then applying the sign gives -LONG_MAX, which is the minimum value of long. So that's valid.

So, the code would not have any overflow in the negative direction, as long as the digits are <= LONG_MAX.

So, the code for processing the digits ensures that the digits form a number that is <= LONG_MAX. Thus, when applying the sign, the value is within the range of long.

Therefore, the code can proceed as follows:

Check for sign, then process digits, ensuring that the digits form a number <= LONG_MAX. Then, apply the sign and store the value.

But what about the case where the digits are 0? For example, the input is "0", which is valid.

So, the code must process that correctly.

Now, putting all this together.

First, the function:

int parse_long(const char *s, long *out) {

   // check for NULL or empty string

   if (s == NULL || s[0] == '\0') {

      return -1;

   }

   // check for sign

   int sign = 1;

   if (s[0] == '-') {

      sign = -1;

      s++;

   } else if (s[0] == '+') {

      s++;

   }

   // Now, check that there is at least one digit

   if (s[0] == '\0') {

      return -1;

   }

   // process the digits

   long value = 0;

   while (*s != '\0') {

      char c = *s++;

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

   // Apply the sign

   long result = (long)(sign * value);

   // Check if the result is within the range of long

   // Wait, but during processing, we already ensured that value is <= LONG_MAX.

   // So, if sign is positive, result is <= LONG_MAX.

   // If sign is negative, result is >= -LONG_MAX.

   // So, the result is within the range of long.

   // So, store the result.

   *out = result;

   return 0;

}

