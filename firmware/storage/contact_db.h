#ifndef FF_CONTACT_DB_H
#define FF_CONTACT_DB_H
#include <stdint.h>
#include <stddef.h>
#define FF_CONTACT_BYTES 24u
#define FF_CONTACT_HEADER 32u
typedef enum { FF_OK, FF_EMPTY, FF_RANGE, FF_IO, FF_FORMAT } ff_status;
typedef int (*ff_read_fn)(void *, uint32_t, void *, size_t);
typedef struct { ff_read_fn read; void *ctx; uint32_t capacity; } ff_contact_db;
/* Read-only snapshot. Caller must serialize access; no physical flash writes. */
ff_status ff_contact_open(ff_contact_db *db, ff_read_fn read, void *ctx, uint32_t length);
ff_status ff_contact_get(const ff_contact_db *db, uint32_t slot, uint8_t out[24]);
uint32_t ff_crc32(uint32_t crc, const uint8_t *data, size_t length);
#endif
