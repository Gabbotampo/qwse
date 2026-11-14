```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (!from || strlen(from) == 0) return NULL;
    
    size_t s_len = strlen(s);
    size_t from_len = strlen(from);
    size_t to_len = strlen(to);
    
    size_t count = 0;
    const char *pos = s;
    while ((pos = strstr(pos, from)) != NULL) {
        count++;
        pos += from_len;
    }
    
    size_t new_len = s_len + (to_len - from_len) * count;
    char *result = (char *)malloc(new_len + 1);
    if (!result) return NULL;
    
    char *dest = result;
    pos = s;
    while ((pos = strstr(pos, from)) != NULL) {
        size_t len = pos - s;
        memcpy(dest, s, len);
        dest += len;
        memcpy(dest, to, to_len);
        dest += to_len;
        s = pos + from_len;
    }
    memcpy(dest, s, s_len - (pos - s));
    dest += s_len - (pos - s);
    *dest = '\0';
    
    return result;
}
```