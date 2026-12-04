#include "layout.h"
bool ff_region_valid(ff_region r, uint32_t cap, uint32_t align) {
 return align && r.length && r.start % align == 0 && r.length % align == 0 && r.start <= cap && r.length <= cap-r.start;
}
bool ff_region_disjoint(ff_region a, ff_region b) {
 if (!a.length || !b.length) return false;
 return a.start <= b.start ? a.length <= b.start-a.start : b.length <= a.start-b.start;
}
