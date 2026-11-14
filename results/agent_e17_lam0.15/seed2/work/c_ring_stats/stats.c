#include "stats.h"
#include <limits.h>

double ring_mean(const ring_t *r) {
    if (ring_count(r) == 0)
        return 0.0;
    long sum = 0;
    for (size_t i = 0; i < ring_count(r); i++)
        sum += ring_get(r, i);
    return (double)sum / (double)ring_count(r);
}

int ring_max(const ring_t *r) {
    int best = INT_MIN;
    for (size_t i = 0; i < ring_count(r); i++)
        if (ring_get(r, i) > best)
            best = ring_get(r, i);
    return best;
}
