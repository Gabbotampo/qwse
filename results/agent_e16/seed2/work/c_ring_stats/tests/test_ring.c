#include <assert.h>
#include <stdio.h>
#include "../ring.h"
#include "../stats.h"

int main(void) {
    ring_t r;
    assert(ring_init(&r, 3) == 0);
    ring_push(&r, 1);
    ring_push(&r, 2);
    ring_push(&r, 3);
    assert(ring_get(&r, 0) == 1 && ring_get(&r, 2) == 3);
    ring_push(&r, 4);
    assert(ring_count(&r) == 3);
    assert(ring_get(&r, 0) == 2);
    assert(ring_get(&r, 2) == 4);
    assert(ring_max(&r) == 4);
    ring_free(&r);
    puts("ok");
    return 0;
}
