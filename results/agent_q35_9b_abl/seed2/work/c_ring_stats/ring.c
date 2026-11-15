#include <stdlib.h>
#include "ring.h"

int ring_init(ring_t *r, size_t cap) {
    r->data = calloc(cap, sizeof *r->data);
    r->cap = cap;
    r->head = 0;
    r->count = 0;
    return r->data ? 0 : -1;
}

void ring_free(ring_t *r) {
    free(r->data);
    r->data = NULL;
}

void ring_push(ring_t *r, int v) {
    r->data[(r->head + r->count) % r->cap] = v;
    if (r->count <= r->cap)
        r->count++;
    else
        r->head = (r->head + 1) % r->cap;
}

int ring_get(const ring_t *r, size_t i) {
    return r->data[(r->head + i) % r->cap];
}

size_t ring_count(const ring_t *r) { return r->count; }
