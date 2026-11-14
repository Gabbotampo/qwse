```c
#include <stdlib.h>
#include <string.h>

char *remove_char(const char *s, char ch) {
    size_t len = strlen(s);
    char *out = malloc((len - 1) + 1); // +1 for null terminator
    int j = 0;
    for (int i = 0; i < len; i++) {
        if (s[i] != ch) out[j++] = s[i];
    }
    out[j] = '\0';
    return out;
}
```