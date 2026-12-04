#ifndef FF_CAPACITY_H
#define FF_CAPACITY_H
#include <stdint.h>
#include <stdbool.h>
/* Host-side planning only; not a physical flash map. */
bool ff_fits(uint32_t available, uint32_t records, uint32_t record_bytes);
#endif
