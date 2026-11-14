<think>
Okay, I need to write a C function called parse_long that takes a string and a long pointer, and returns 0 on success or -1 on error. The function should parse a decimal integer with optional sign, no spaces, and the entire string must be consumed. And I can't use strtol or similar functions. Alright, let's think about how to approach this.

First, I need to check for the optional '+' or '-'. So the first character could be '+' or '-', or it could be a digit. Then, the rest of the characters must be digits. Also, the string can't be empty, so if s is NULL or empty, return -1.

So steps:

1. Check if s is NULL. If so, return -1.
2. Check if the string is empty. If so, return -1.
3. Check the first character for sign. If it's '+' or '-', then move to the next character. If it's a digit, proceed.
4. Then, collect all the digits. Also, need to check that there are at least one digit.
5. After collecting the digits, check if the entire string is consumed.
6. Convert the collected digits into a long. Need to handle overflow.
7. If any error during conversion (like invalid character, overflow), return -1.

Now, how to convert the digits to a long. Let's think about the digits as a string. For example, "123" would be 123. We can loop through each character, convert to a digit, and accumulate the value.

But need to handle large numbers. For example, if the number is larger than LONG_MAX or smaller than LONG_MIN, return -1.

So first, process the sign. Let's have a variable sign = 1. If the first character is '-', sign is -1.

Then, process the digits. For each character, check if it's a digit (0-9). If not, return -1.

We can accumulate the value as a long. But since long can be up to 2^63-1 (for 64-bit), we need to check during accumulation if it's going to overflow.

For example, for each digit, we multiply current value by 10 and add the digit. So:

value = 0;
for (each digit) {
    value = value * 10 + (digit - '0');
    if (value > LONG_MAX) {
        return -1;
    }
}

Wait, but for negative numbers, we need to check if the value is less than LONG_MIN. So, during processing, we can track the sign and check for overflow.

Let me outline the steps:

- Check for s == NULL: return -1.
- Check if s is empty: return -1.
- Check first character for sign.
- Then process the digits, ensuring they are all digits.
- After processing all digits, check if the entire string is consumed.
- Then, convert the digits to a long, considering the sign.
- Check for overflow during the conversion.

So, let's code this step by step.

First, handle the sign:

char sign = 1;
if (s[0] == '-') {
    sign = -1;
    s++;
} else if (s[0] == '+') {
    s++;
}

Then, check if s is now pointing to a valid digit. Also, after the sign, there must be at least one digit. So, if after processing the sign, s is pointing to a null (i.e., the string was just "+" or "-"), then it's invalid.

So, after handling the sign, check if the rest of the string is digits.

Now, process the digits:

long value = 0;
while (*s) {
    if (*s < '0' || *s > '9') {
        return -1;
    }
    value = value * 10 + (*s - '0');
    if (value > LONG_MAX) {
        return -1;
    }
    s++;
}

But wait, after the sign, the digits must be at least one. So, after handling the sign, if s is at the end of the string, then it's invalid. So, after handling the sign, check if s is pointing to a digit. For example, if the string is "-", then after handling sign, s is pointing to '\0', so the digits part is empty. So, return -1.

So, after handling the sign, we need to check that s is not empty. So:

if (s == NULL) return -1; (but s is a char pointer, so after the sign, check if s is pointing to a digit. For example, after sign, if the string is empty, then return -1.

So, during the processing:

After handling the sign, check if s is at the end of the string. For example, if the original string was "+", then after handling the sign, s is pointing to '\0', which is empty. So, return -1.

So, after handling the sign, we need to check that there's at least one digit.

So, after the sign processing:

if (s is at the end of the string) return -1.

Then, process the digits as above.

But during the processing of digits, we have to make sure that the entire string is consumed. So, after processing the digits, s should be at the end of the string.

So, after the loop, check if s is at the end. For example, if the string is "123a", then during processing digits, the loop would stop at 'a', and then return -1.

So, the steps are:

- Check s is not NULL and not empty.
- Handle sign.
- Check if there's at least one digit.
- Process each digit, check for overflow.
- After processing all digits, check if the entire string is consumed.

Now, the code structure:

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    // Now, check if s is at the end (i.e., string was just '+' or '-')
    if (*s == '\0') {
        return -1;
    }

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        value = value * 10 + (c - '0');
        if (value > LONG_MAX) {
            return -1;
        }
        s++;
    }

    // Check if s is at the end of the string (i.e., all digits processed)
    // Since we loop until *s is '\0', then s is at the end.

    *out = sign * value;
    return 0;
}

Wait, but in the loop, the code checks *s != '\0' and increments s. So, after the loop, s is pointing to the end of the string. So, the entire string is consumed. So, that's correct.

But what about the case where the string is "123"?

Let's see:

s is "123".

After sign processing, s is "123".

Loop:

c is '1', value becomes 1. s becomes "23".

c is '2', value becomes 1*10 +2=12. s becomes "3".

c is '3', value becomes 12*10 +3=123. s becomes "".

Loop ends. Then, *out is set to sign * value (which is 1*123=123). return 0.

That's correct.

What about "123a"?

In the loop, after processing '3', s is at 'a', which is not a digit. So, returns -1.

What about "-123"?

sign is -1, s is "123".

process digits as 123, then *out is -123. return 0.

What about "0"?

s is "0". sign is 1. process 0. value is 0. return 0.

What about "0123"? It's valid, as leading zeros are allowed.

What about "123456789012345"?

Check if it's within long range. For example, on a 64-bit system, long is 64 bits, so up to 9,223,372,036,854,775,807. So, if the number is larger than that, returns -1.

So during the loop, after each step, check if value exceeds LONG_MAX.

But how to compute that?

In the code, during each step, value is multiplied by 10 and added the digit. So, if value exceeds LONG_MAX, return -1.

But what about when the value is negative? For example, if the sign is -1, and the digits are 123, then value is 123, and sign * value is -123. But during processing, the value is positive, so the overflow check is for positive.

So, the code checks for value > LONG_MAX. For negative numbers, we need to check if value < LONG_MIN. But how?

Wait, the code as written only checks for value > LONG_MAX. So, for example, if the digits are 10000000000000000000 (which is 1e18), and the long is 64 bits, then the value would overflow.

But in the code, during the processing of digits, after each step, we check if value > LONG_MAX. So that's correct.

But for negative numbers, the value is positive. So, during processing, the code checks for overflow in the positive direction. For example, if the number is -9223372036854775808, then during processing, the digits are 9223372036854775808, which is larger than LONG_MAX (which is 9223372036854775807). So, during processing, the code would return -1.

But what about when the number is exactly LONG_MAX? It's okay.

So, the code correctly checks for overflow in the positive direction.

But what about when the number is negative and the digits are such that the value is less than LONG_MIN? For example, if the number is -9223372036854775809, then the digits would be 9223372036854775809, which is larger than LONG_MAX, so the code would return -1.

So the code is correct.

Now, what about the case where the string is "12345678901234567890"?

We need to check if the value exceeds LONG_MAX.

But the code checks during each step.

So, the code seems correct.

Now, what about the case where the string is "12345678901234567890" and the digits are processed, but during the loop, value exceeds LONG_MAX. Then, returns -1.

Now, the code for the function:

We need to include headers. The function uses long, so include <stdlib.h> for long, but since the function is not using strtol, etc., maybe not needed. But the function is in C, so include <stdio.h> or <stdlib.h>?

Well, the function uses long, which is from <stdlib.h> or <stdint.h>. But in C, long is a standard type.

So, the headers needed are <stdlib.h> for long? Or maybe not. The function doesn't need any headers except for the standard ones. Since the function is in C, we need to include <stdio.h> if we use any functions from it, but here, we don't. So, the function can be written without headers, but to be safe, perhaps include <stdio.h>?

Wait, the function is declared as taking const char *s and long *out. The long type is part of the standard C types, so no headers needed. But the function may need to use some functions from <stdlib.h>, but in this code, we don't use any. So, the code can be written without any headers. But since the code is in C, and the function is written as is, the headers needed are probably <stdio.h> for the function's declaration? Or not.

Actually, the function doesn't use any functions from headers. So, the code can be written with no headers. But in C, the code must have a header if it uses certain types. But long is a standard type, so no headers are needed.

But the function is written as a C function, so the code should include the necessary headers. For example, if the function uses any functions from <stdlib.h>, but in this case, it's not. So, perhaps no headers are needed. However, the function returns 0 or -1, which are standard.

So, the code can be written as:

#include <stdio.h> ?

But the user hasn't specified. The question says to include the headers needed. Since the function uses long, which is in <stdlib.h> or <stdint.h>, but in C, long is part of the standard types. So, perhaps no headers are needed. But to be safe, include <stdlib.h>?

But the code doesn't use any functions from those headers. So, the code can be written without any headers. However, the function is written as a C function, so the headers needed are:

The function uses long, which is a standard type. So, no headers are needed. But to be safe, include <stdio.h> for the function's declaration? Or perhaps the function doesn't need any headers.

So, the code can be written as:

#include <stdio.h> ?

But the user says to include the headers needed. Since the function uses long, which is a standard type, and the function returns 0 and -1, which are standard, no headers are needed. So, the code can be written without any headers.

But in C, the function is written as a standalone function, so the code must have the necessary includes for the types used. For example, if the code uses long, which is part of the standard C types, no include is needed. So, the code can be written as:

int parse_long(const char *s, long *out) {
    // code
}

But the function uses long, which is part of the C standard. So, the code can be written without any headers.

But in C, the function is written as a standalone function, so the headers needed are those that are required for the function. Since the function doesn't use any functions from headers, no headers are needed.

So, the code can be written with no headers. However, the user might expect to include <stdio.h> for the function's declaration. But the code doesn't need it.

So, the code is:

#include <stdio.h> ?

No, because the code doesn't use any functions from it. So, the code can be written without headers.

But the function is written in C, and the code is to be written as a complete code block. So, the code must include the necessary headers. Since the function uses long, which is a standard type, and the function is written in C, the code may not need any headers. But the function is written as a standalone function, so the code can be written as:

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') return -1;

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        value = value * 10 + (c - '0');
        if (value > LONG_MAX) {
            return -1;
        }
        s++;
    }

    *out = sign * value;
    return 0;
}

But wait, the code uses LONG_MAX. So, we need to include <limits.h> to use LONG_MAX.

Ah, right! The code uses LONG_MAX, which is defined in <limits.h>. So, the function must include <limits.h> to use LONG_MAX.

So, the code must include <limits.h> for LONG_MAX. Therefore, the headers needed are <limits.h> and <stdio.h>? Or just <limits.h>?

The function uses long, which is standard, and LONG_MAX is from <limits.h>.

So, the code must include <limits.h> to use LONG_MAX.

So, the code should include:

#include <limits.h>

But the function is written in C, and the code is to be written as a complete code block. So, the code will include the necessary headers.

So, the final code:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') return -1;

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        value = value * 10 + (c - '0');
        if (value > LONG_MAX) {
            return -1;
        }
        s++;
    }

    *out = sign * value;
    return 0;
}

But wait, in the code, after handling the sign, we check if *s is '\0' (i.e., the string was just '+' or '-'). Then, process the digits. But what about the case where the string is "123"?

The code proceeds to process the digits, and after the loop, s is at the end of the string.

Now, what about the case where the string is "0"?

The code handles it.

What about the case where the value is exactly LONG_MAX?

For example, if the string is "9223372036854775807", then the code processes each digit, and during the loop, the value is 9223372036854775807, which is equal to LONG_MAX, so returns 0.

What about if the string is "9223372036854775808"? The code would process the digits, and during the loop, when the last digit is added, value becomes 9223372036854775808, which is larger than LONG_MAX, so returns -1.

Now, what about the case where the string is "12345678901234567890" (which is 12345678901234567890) and the long is 64 bits. So, the code checks during processing if value exceeds LONG_MAX.

So, the code is correct.

Now, check for the case where the string is "12345678901234567890" and the value is within the long range.

Now, the code is correct.

Now, what about the case where the string is "12345678901234567890" and the value is exactly LONG_MAX. The code returns 0.

What about the case where the string is "12345678901234567890" and the value is less than LONG_MAX? The code returns 0.

Now, the code also checks for invalid characters. For example, "12a3" returns -1.

Also, the code checks that the entire string is consumed. For example, "123abc" would return -1.

What about the case where the string is "12345678901234567890" and after processing, s is at the end of the string. Then, it is correct.

Now, what about the case where the string is "12345678901234567890" and the value is 12345678901234567890, which is larger than LONG_MAX (which is 9223372036854775807 for 64-bit long). So, the code returns -1.

So, the code is correct.

Now, check for the case where the string is "12345678901234567890" and the value is 9223372036854775807 (LONG_MAX), then code returns 0.

Now, what about the case where the string is "12345678901234567890" and the value is 9223372036854775808 (LONG_MAX + 1). The code returns -1.

So, the code is correct.

Now, what about the case where the string is "0"?

The code returns 0, and *out is 0.

Now, what about the case where the string is "-0"?

The code processes the '-', then processes '0', which is valid. The value is 0, sign is -1, so *out is 0.

What about the case where the string is "+0"?

The code processes '+', then '0', which is valid. *out is 0.

Now, the code handles leading zeros, which is correct.

Now, what about the case where the string is "12345678901234567890" and the value is within the long range.

So, the code is correct.

Now, the code includes <limits.h> for LONG_MAX.

So, the code should include that header.

Now, the code also needs to handle the case where the string is "12345678901234567890" and the value is less than LONG_MIN (for negative numbers). For example, if the string is "-9223372036854775809", then during processing, the value is 9223372036854775809, which is larger than LONG_MAX (9223372036854775807), so returns -1.

So, the code handles that case.

Now, the code checks for overflow during processing. So, the code is correct.

Now, the code also checks that the entire string is consumed. For example, if the string is "123", the code processes all digits and returns 0.

So, the code is correct.

Now, the code returns -1 on any error, including:

- NULL string
- empty string
- invalid character
- value outside long range.

So, the code meets the requirements.

Now, the code includes <limits.h> for LONG_MAX.

So, the final code is:

#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') return -1;

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        value = value * 10 + (c - '0');
        if (value > LONG_MAX) {
            return -1;
        }
        s++;
    }

    *out = sign * value;
    return 0;
}

But wait, in the code, after handling the sign, we check if *s is '\0' (i.e., the string was just '+' or '-'). For example, if the string is "+", then after handling the sign, s is at '\0', so returns -1.

Yes.

Now, what about the case where the string is "123" and the code processes it correctly.

Yes.

Now, the code is correct.
</think>

```c
#include <limits.h>

int parse_long(const char *s, long *out) {
    if (s == NULL) return -1;
    if (*s == '\0') return -1;

    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    if (*s == '\0') return -1;

    long value = 0;
    while (*s != '\0') {
        char c = *s;
        if (c < '0' || c > '9') {
            return -1;
        }
        value = value * 10 + (c - '0');
        if (value > LONG_MAX) {
            return -1;
        }
        s++;
    }

    *out = sign * value;
    return 0;
}
```