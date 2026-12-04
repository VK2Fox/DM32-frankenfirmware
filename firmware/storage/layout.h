#ifndef FF_LAYOUT_H
#define FF_LAYOUT_H
#include <stdint.h>
#include <stdbool.h>
typedef struct { uint32_t start, length; } ff_region;
/* Half-open offsets; no physical address is authorised by this API. */
bool ff_region_valid(ff_region r, uint32_t capacity, uint32_t alignment);
bool ff_region_disjoint(ff_region a, ff_region b);
#endif
