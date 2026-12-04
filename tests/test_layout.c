#include <assert.h>
#include "layout.h"
int main(void) {
 assert(ff_region_valid((ff_region){0xF00000,0x100000},0x1000000,4096));
 assert(!ff_region_valid((ff_region){0xF00000,0x101000},0x1000000,4096));
 assert(!ff_region_valid((ff_region){0xFFFFFFFF,4096},0x1000000,4096));
 assert(ff_region_disjoint((ff_region){0x87620,1024*24},(ff_region){0x8D620,128}));
 assert(!ff_region_disjoint((ff_region){0x87620,1025*24},(ff_region){0x8D620,128}));
 return 0;
}
