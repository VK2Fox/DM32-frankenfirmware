#include "capacity.h"
bool ff_fits(uint32_t available, uint32_t records, uint32_t record_bytes) {
    return record_bytes != 0 && records <= available / record_bytes;
}
