<think>
Okay, I need to write a C function called parse_long that takes a string and returns 0 on success, -1 on error. The function should parse a decimal integer, handling optional '+' or '-', and then one or more digits. Also, it must consume the entire string, no spaces, and check for range.

First, I'll think about the steps. The function needs to check if the string is valid. Let's start by checking if the string is NULL or empty. If it's empty, return -1.

Then, check the first character for a sign. If it's '+' or '-', we'll note that and move to the next character. Then, we need to process digits. But we have to make sure there's at least one digit. Also, the entire string must be consumed.

So, for each character after the sign, we check if it's a digit. If any non-digit is found, return -1. Also, we need to accumulate the digits into a long. But since long can be up to 2^63-1, we need to check if the value exceeds that. Wait, but the function should return -1 if the value is outside the range of long. So, during parsing, we have to track the value and check for overflow.

But how to do that without using strtol or strtoll? Let's think. We can process each digit, multiply the current value by 10 and add the new digit. But we have to check for overflow. For example, if the current value is larger than LONG_MAX / 10, then adding a new digit would overflow.

So, for each digit, we can check if the current value is beyond the limit. Let's think about the maximum and minimum values for long. Let's assume that long is a 64-bit signed integer. So LONG_MAX is 9223372036854775807, LONG_MIN is -9223372036854775808.

So during parsing, if the sign is positive, we check if the value exceeds LONG_MAX. If the sign is negative, we check if the value exceeds LONG_MIN (but with the sign, so the actual value is -value).

So, steps:

1. Check if s is NULL or empty. If yes, return -1.

2. Check the first character for sign. If it's '+' or '-', note the sign and start processing digits from the next character. Otherwise, start processing digits from the first character.

3. Process each digit, accumulating the value. Also, check for overflow.

4. After processing all digits, check if the entire string was consumed. If not, return -1.

So, let's code this.

First, the function signature is int parse_long(const char *s, long *out). The headers needed are stdio.h for printf maybe, but since we're not using sscanf, maybe just stdlib.h for strtol? Wait, but the user says not to use strtol, strtoll, etc. So we need to implement the parsing manually.

So, the code:

First, check if s is NULL or empty. If s is NULL, return -1. If s is empty, return -1.

Then, check for sign. Let's have a variable sign. Initialize sign to 1. If the first character is '-', then sign is -1. Then, increment the pointer.

Then, process digits. For each character in the string after the sign, check if it's a digit. Also, check that there's at least one digit.

So, let's have a loop. Let's have a variable current_value, which starts at 0. Then, for each digit, current_value = current_value * 10 + (digit - '0').

But during this process, we need to check for overflow. For example, if the current_value is greater than LONG_MAX / 10, then adding another digit would overflow. Similarly for negative numbers.

So, during the loop, after each step, check if current_value exceeds the maximum allowed value.

Let me think about the steps:

For positive numbers:

If the current_value * 10 + digit exceeds LONG_MAX, then it's an overflow. So, for example, if the current_value is 922337203685477580, and the next digit is 7, then 922337203685477580 * 10 + 7 = 9223372036854775807 which is LONG_MAX. So that's okay. But if it's 9223372036854775808, then that's beyond.

So, for each digit, we can check:

if (current_value > LONG_MAX / 10) then overflow.

Similarly for negative numbers: if the current_value is less than LONG_MIN / 10, then adding a digit would make it go below.

But how to handle the sign? Let's think. For example, if the sign is negative, then the value is -current_value. So, during processing, we can accumulate the absolute value, then apply the sign.

So, during processing, we can calculate the absolute value, and then check for overflow.

So, let's proceed:

Initialize current_value to 0.

For each character in the string after the sign:

Check if the character is a digit. If not, return -1.

Then, check if current_value * 10 + digit exceeds LONG_MAX (for positive) or is less than LONG_MIN (for negative). Wait, but the sign is applied after the digits are processed.

So, for example, if the sign is negative, then the value is -current_value. So, during processing, the current_value is the absolute value. So, for example, if the digits are 123, and the sign is negative, the value is -123. So, during processing, the current_value is 123, and then we apply the sign.

So, for checking overflow, we can process the digits as a positive number, then apply the sign. So, during processing, we check if the current_value exceeds LONG_MAX, which would be an overflow. If the sign is negative, then the value is -current_value, which could be less than LONG_MIN.

So, during processing, we need to check for overflow in the positive direction. Then, after processing all digits, check if the sign is negative and the value is such that -current_value is less than LONG_MIN.

So, the code steps:

Check for sign. Then, process digits, accumulating current_value. Also, check for overflow during accumulation.

Once all digits are processed, check if the entire string was consumed. If not, return -1.

So, let's code this.

First, check if s is NULL or empty. If s is NULL, return -1. If s is empty, return -.

Then, check for sign. Let's have a variable sign = 1. If the first character is '-', then sign = -1, and increment the pointer. Then, check if the rest of the string is digits.

Then, loop through the rest of the string. For each character:

if it is not a digit, return -1.

Else, process the digit.

But during processing, we need to check for overflow.

So, let's have:

current_value = 0

for each c in s (after sign):

   digit = c - '0'

   if current_value > LONG_MAX / 10:

       return -1

   current_value = current_value * 10 + digit

   if current_value > LONG_MAX:

       return -1

Wait, but that's not correct. Because if the current_value is exactly LONG_MAX / 10, then multiplying by 10 and adding the digit could be up to LONG_MAX.

So, for example, if current_value is 922337203685477580, then adding a 7 gives 9223372036854775807 which is LONG_MAX. So, the check is:

if current_value > LONG_MAX / 10, then overflow. But if current_value is exactly LONG_MAX / 10, then after multiplying by 10 and adding the digit, it can be up to LONG_MAX.

So, the code for checking overflow during each step would be:

if (current_value > LONG_MAX / 10) {

   return -1;

}

current_value = current_value * 10 + digit;

if (current_value > LONG_MAX) {

   return -1;

}

But how to handle the case where the digit is 0, and the current_value is 0. Well, that's okay.

So, during the loop, for each digit, we check if the current_value * 10 + digit would exceed LONG_MAX.

But for the negative case, after processing the digits, we check if the value is such that sign * current_value is less than LONG_MIN.

So, after processing all digits, we check if the sign is negative and current_value exceeds (LONG_MIN / -sign). For example, if sign is -1, then the value is -current_value. So, we need to check if current_value > (LONG_MIN) / -sign. Because -current_value < LONG_MIN => current_value > LONG_MIN * -1 (since sign is -1).

Wait, for example, LONG_MIN is -2^63. So, if sign is -1, then the value is -current_value. We need to check if that is less than LONG_MIN. So:

- current_value < LONG_MIN

=> current_value > -LONG_MIN

=> current_value > 2^63 - 1 (since LONG_MIN is -2^63).

But LONG_MAX is 2^63 - 1. So, if current_value is greater than LONG_MAX, then -current_value is less than LONG_MIN.

So, during the processing, after the digits are processed, if the sign is negative, then the value is -current_value. So, we need to check if current_value exceeds LONG_MAX. Because if it does, then -current_value is less than LONG_MIN.

So, in code:

if (sign == -1) {

   if (current_value > LONG_MAX) {

       return -1;

   }

}

Wait, but that's not correct. Because if the current_value is exactly LONG_MAX, then -current_value is -LONG_MAX, which is >= LONG_MIN. So, the check should be if current_value > LONG_MAX, then it's an overflow. But if the sign is negative, and current_value is exactly LONG_MAX, then -current_value is -LONG_MAX, which is within the range of long.

So, in the case of sign being negative, the value is -current_value. So, if current_value is larger than LONG_MAX, then -current_value is less than LONG_MIN. So, that's an overflow.

So, during the processing of the digits, we need to check if the current_value is more than LONG_MAX. Because if the sign is negative, then the value is -current_value, which could be less than LONG_MIN.

So, during the loop processing digits, we check if the current_value exceeds LONG_MAX. For example, during the loop, after each digit, we check if current_value exceeds LONG_MAX. If so, return -1.

Wait, but in the loop, during the processing of each digit, we can check:

if (current_value > LONG_MAX / 10) {

   return -1;

}

current_value = current_value * 10 + digit;

if (current_value > LONG_MAX) {

   return -1;

}

So, this way, even for the case where the sign is negative, the code checks if the digits are beyond the maximum possible value, and then applies the sign. For example, if the digits are 10000000000000000000 (which is more than LONG_MAX), then the code returns -1.

But if the sign is negative, then the value is -current_value, which is less than LONG_MIN. So, the code returns -1.

So, the code for the loop would be:

for (i = start; i < len; i++) {

   c = s[i];

   if (c < '0' || c > '9') {

       return -1;

   }

   digit = c - '0';

   if (current_value > LONG_MAX / 10) {

       return -1;

   }

   current_value = current_value * 10 + digit;

   if (current_value > LONG_MAX) {

       return -1;

   }

}

Wait, but this may not handle the case where the current_value is exactly LONG_MAX / 10, and the digit is 9, which would make it LONG_MAX.

So, the code is correct.

So, after processing all digits, we need to check that the entire string was consumed. For example, if the string is "123a", then after processing the 'a' is not a digit, so return -1.

So, the code should check that all characters after the sign are digits. So, the loop must process all the characters until the end of the string.

So, in code, after the sign, we have to loop through the rest of the string, and for each character, check if it's a digit. If not, return -1. Also, if there are no digits, return -1.

So, the code steps:

Check for sign, then process digits. For example, if the string is "-12a", then after processing the digits '1' and '2', the next character is 'a', which is invalid.

So, during the loop, we need to check that each character is a digit, and that there is at least one digit.

So, the code:

After checking the sign, we have a pointer to the next character. Then, loop through the rest of the string. For each character, check if it is a digit. If not, return -1. Also, check that there is at least one digit.

So, the code:

current_value = 0;

i = start;

while (i < len) {

   c = s[i];

   if (c < '0' || c > '9') {

       return -1;

   }

   digit = c - '0';

   if (current_value > LONG_MAX / 10) {

       return -1;

   }

   current_value = current_value * 10 + digit;

   if (current_value > LONG_MAX) {

       return -1;

   }

   i++;

}

if (i != len) {

   return -1;

}

Wait, but that would check that all characters are digits, but also that there is at least one digit. Because if the string is "-+" (sign and no digits), then the loop would not run, and i would be 0, which is not equal to len (2). So, return -1.

So, that's correct.

So, the code:

Now, putting all together.

First, check if s is NULL or empty. So:

if (s == NULL || s[0] == '\0') {

   return -1;

}

Then, check for sign:

int sign = 1;

if (s[0] == '-') {

   sign = -1;

   start = 1;

} else if (s[0] == '+') {

   start = 1;

} else {

   start = 0;

}

Wait, but the code needs to check that the sign is either '+' or '-', and then process the rest of the string. So, the code can have:

start = 0;

if (s[0] == '-') {

   sign = -1;

   start = 1;

} else if (s[0] == '+') {

   start = 1;

}

But then, if the string starts with a sign, and then the rest is digits. But we need to make sure that there's at least one digit.

So, the code for the start variable:

int start = 0;

if (s[0] == '-') {

   sign = -1;

   start = 1;

} else if (s[0] == '+') {

   start = 1;

}

Then, the loop starts from start. But we need to check that there are digits after the sign. For example, if the string is "+", then start is 1, but s[1] is '\0', so the loop will not run, and the code returns -1.

So, the code:

current_value = 0;

int len = strlen(s);

for (i = start; i < len; i++) {

   c = s[i];

   if (c < '0' || c > '9') {

       return -1;

   }

   digit = c - '0';

   if (current_value > LONG_MAX / 10) {

       return -1;

   }

   current_value = current_value * 10 + digit;

   if (current_value > LONG_MAX) {

       return -1;

   }

}

if (i != len) {

   return -1;

}

So, after processing all digits, check that the entire string was consumed. But the loop runs from start to len-1. So, after the loop, i is len. So, the check is if (i != len) ?

Wait, the loop is for (i = start; i < len; i++) { ... }

So, after the loop, i is len. So, if during the loop, all characters were processed (i reaches len), then the loop is done. So, the check is if (i != len) ?

No, if the loop runs from start to len-1, then after the loop, i is len. So, the loop is executed for all characters from start to len-1. So, if the loop is executed, then i is len. So, the check is that after the loop, i == len. If not, then there are characters left. Wait, no. For example, if the loop runs for i from start to len-1, then after the loop, i is len. So, if all characters from start to len-1 were processed, then the loop is done. So, the code after the loop is:

if (i != len) {

   return -1;

}

But wait, if the loop runs for all characters, then i is len. So, the check is if (i != len) returns false. So, that's correct.

But wait, the loop is:

for (i = start; i < len; i++) { ... }

So, during the loop, i runs from start to len - 1. So, after the loop, i is len.

So, if the loop processed all the characters (i reaches len), then the loop is done. So, the code after the loop is:

if (i != len) {

   return -1;

}

Which would be false. So, that's correct.

But if the loop didn't process all the characters, like in the case where the string is "