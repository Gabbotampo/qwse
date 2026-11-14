```c
#include <stdlib.h>
#include <string.h>

char *remove_char(const char *s, char ch) {
    char *out = malloc(strlen(s) + 1); // +1 for null terminator
    int j = 0;
    for (int i = 0; i <= strlen(s); i++) {
        if (s[i] != ch) out[j++] = s[i];
    }
    out[j] = '\0'; // Null-terminate the string
    return out;
}
```