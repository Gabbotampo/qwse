```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *str_replace(const char *s, const char *from, const char *to) {
    if (from == NULL || *from == '\0') {
        return NULL;
    }

    size_t len_from = strlen(from);
    size_t len_to = strlen(to);
    size_t len_s = strlen(s);

    if (len_s == 0) {
        // If s is empty, return a copy of to if from matches empty string? 
        // Actually, if s is empty and from is non-empty, result is just "to" repeated? 
        // No, standard behavior: if s is empty, result is a copy of s (which is empty) 
        // unless we consider the first occurrence. Let's assume standard logic:
        // If len_s < len_from, no replacement happens.
        return (len_s < len_from) ? (char *)malloc(len_s + 1) : (char *)malloc(len_s + 1);
    }

    // Allocate enough space: worst case every char in s is replaced by len_to
    size_t max_len = len_s - len_from + len_to;
    char *result = (char *)malloc(max_len + 1);
    if (result == NULL) return NULL;

    char *p = result;
    char *scan = (char *)s;

    while (*scan != '\0') {
        // Check if substring starting at scan matches 'from'
        if (strncmp(scan, from, len_from) == 0) {
            // Check bounds to ensure non-overlapping (we handle overlap by advancing)
            // But we need to check if the 'from' actually fits or if it's the last chunk
            if (len_from > 0 && (scan + len_from) > (scan + len_from)) { 
                // Actually simpler: just advance pointer
            }

            // Place 'to'
            size_t len_to_copy = len_to;
            for (size_t i = 0; i < len_to_copy; ++i) {
                *p++ = to[i];
            }
            // Advance scan by len_from
            scan += len_from;
            // Advance result pointer by len_from (since we overwrote 'to' length into 'result')
            // Wait, 'result' started at 'scan' offset? No, 'p' tracks result.
            // We placed 'to' into 'p', now 'p' is at result + len_to.
            // We advanced 'scan' by len_from.
            // So next iteration compares result[p] with s[scan].
            // But wait, if we advanced scan, we need to make sure result reflects that.
            // Actually, we can just keep 'p' and 'scan' in sync relative to the original string logic.
            
            // Correction: 
            // Option 1: Treat 'result' as a growing buffer.
            // When we find 'from' at 'scan' (relative to original s), we put 'to' into 'result'.
            // But 'result' starts at index 0. 'scan' starts at index 0.
            
            // Let's refine:
            // p points to current write position in result.
            // scan points to current read position in s.
            // If s[scan] matches from[0], we write to[p]... to[p+len_to-1]
            // Then advance p by len_to.
            // Then advance scan by len_from.
            
            // However, we need to handle the initial alignment.
            // Let's restart the logic cleanly.
        }
    }

    // Re-implementing cleanly:
    // We need a buffer large enough to hold the result.
    // Strategy: Use 'scan' to traverse 's' and 'p' to write into 'result'.
    
    // Reset pointers
    p = result;
    scan = (char *)s;

    while (*scan != '\0') {
        // Check if 'from' matches starting at 'scan'
        // We must ensure we don't go out of bounds if len_from > 0
        if (strncmp(scan, from, len_from) == 0) {
            // Check if we are at the end and 'from' fits (already handled by strlen logic mostly)
            // But specifically, if len_from > 0, we can replace.
            
            // Write 'to' into result
            size_t len_to_copy = len_to;
            for (size_t i = 0; i < len_to_copy; ++i) {
                *p++ = to[i];
            }
            
            // Advance 'scan' by len_from
            scan += len_from;
            
            // Now 'p' is advanced by len_to.
            // But wait, in the next iteration, we compare *scan (from s) with *p (from result)?
            // No, we compare *scan (current char in s) with *scan (current char in from) via strncmp.
            // The issue is: if we advance 'scan', we are effectively skipping chars in 's'.
            // But 'p' is tracking where we are in 'result'.
            // Is 'p' aligned with 'scan'?
            // Initially p=0, scan=0.
            // If we replace, p += len_to, scan += len_from.
            // Next iteration, strncmp(scan, from...) compares s[scan] with from[0]. Correct.
            // Then we write to 'p'.
            // So p must start at 0.
            
            // Wait, in the first pass above, I didn't reset 'p' relative to 'scan' logic correctly?
            // Let's trace:
            // s = "hello", from = "ell", to = "x"
            // p=0, scan=0.
            // strncmp("hello", "ell", 3) -> matches.
            // Write "x" to p (p becomes 1).
            // Advance scan by 3 ("hello" -> "o").
            // Next loop: strncmp("o", "ell"... wait, "o" vs "ell" fails).
            // Write "o" to p (p becomes 2).
            // Result: "xo". Correct.
            
            // Edge case: s = "hell", from="ell", to="x"
            // p=0, scan=0.
            // strncmp("hell", "ell", 3) matches.
            // Write "x" to p (p=1).
            // Advance scan by 3 ("hell" -> "l").
            // Next loop: strncmp("l", "ell"... wait, 'l' vs 'e' fails).
            // Write "l" to p (p=2).
            // Result: "xl". Correct.
            
            // So the