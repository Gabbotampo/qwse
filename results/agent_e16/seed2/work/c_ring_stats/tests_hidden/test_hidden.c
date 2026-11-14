#include <assert.h>
#include <stdio.h>
#include "../ring.h"
#include "../stats.h"

int main(void) {
    ring_t r;
    assert(ring_init(&r, 4) == 0);
    assert(ring_mean(&r) == 0.0);
    ring_push(&r, 2);
    ring_push(&r, 4);
    assert(ring_mean(&r) == 3.0);
    assert(ring_max(&r) == 4);
    for (int v = 5; v <= 11; v++)
        ring_push(&r, v);          /* buffer holds 8 9 10 11 */
    assert(ring_count(&r) == 4);
    for (size_t i = 0; i < 4; i++)
        assert(ring_get(&r, i) == (int)(8 + i));
    assert(ring_mean(&r) == 9.5);
    assert(ring_max(&r) == 11);
    ring_free(&r);

    assert(ring_init(&r, 3) == 0);
    ring_push(&r, -7);
    ring_push(&r, -3);
    assert(ring_max(&r) == -3);
    assert(ring_mean(&r) == -5.0);
    ring_push(&r, -9);
    ring_push(&r, -4);           /* -3 -9 -4 */
    assert(ring_get(&r, 0) == -3 && ring_get(&r, 1) == -9 && ring_get(&r, 2) == -4);
    assert(ring_max(&r) == -3);
    ring_free(&r);
    puts("hidden ok");
    return 0;
}
