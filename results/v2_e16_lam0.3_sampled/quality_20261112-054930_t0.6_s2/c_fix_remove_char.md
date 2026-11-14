```c
#include <stdlib.h>
#include <string.h>

char *remove_char(const char *s, char ch) {
    size_t len = strlen(s);
    char *out = malloc(len);
    int j = 0;
    for (size_t i = 0; i < len; i++) {
        if (s[i] != ch) out[j++] = s[i];
    }
    return out;
}
```