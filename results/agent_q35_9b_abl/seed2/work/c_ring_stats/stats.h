#ifndef STATS_H
#define STATS_H
#include "ring.h"

double ring_mean(const ring_t *r);   /* 0.0 when empty */
int ring_max(const ring_t *r);       /* undefined when empty */
#endif
