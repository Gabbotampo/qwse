#include <stdio.h>
#include <stdlib.h>
#include "ring.h"
#include "stats.h"

int main(int argc, char **argv) {
    ring_t r;
    if (ring_init(&r, 4) != 0)
        return 1;
    for (int i = 1; i < argc; i++)
        ring_push(&r, atoi(argv[i]));
    printf("count=%zu mean=%.2f max=%d\n", ring_count(&r), ring_mean(&r), ring_count(&r) ? ring_max(&r) : 0);
    ring_free(&r);
    return 0;
}
