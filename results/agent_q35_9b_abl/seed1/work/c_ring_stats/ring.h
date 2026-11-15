#ifndef RING_H
#define RING_H
#include <stddef.h>

typedef struct {
    int *data;
    size_t cap;
    size_t head;   /* index of the oldest element */
    size_t count;
} ring_t;

int ring_init(ring_t *r, size_t cap);        /* 0 on success */
void ring_free(ring_t *r);
void ring_push(ring_t *r, int v);            /* overwrites the oldest element when full */
int ring_get(const ring_t *r, size_t i);     /* i = 0 is the oldest element, i < count */
size_t ring_count(const ring_t *r);
#endif
