#include <assert.h>
#include <stdint.h>
#include "capacity.h"
int main(void) {
 assert(ff_fits(48000,1000,48));
 assert(!ff_fits(47999,1000,48));
 assert(!ff_fits(UINT32_MAX,UINT32_MAX,48));
 assert(!ff_fits(100,1,0));
 assert(ff_fits(960000,20000,48));
 return 0;
}
