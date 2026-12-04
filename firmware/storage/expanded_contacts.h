#ifndef FF_EXPANDED_CONTACTS_H
#define FF_EXPANDED_CONTACTS_H
#include <stdint.h>
#include <stdbool.h>
#define FF_CONTACT_MAX 20000u
#define FF_CONTACT_LEGACY 1024u
#define FF_CONTACT_RECORD 24u
#define FF_CONTACT_EXT_RECORD 32u
#define FF_CONTACT_HEADER 4096u
#define FF_CONTACT_REGION 1048576u
typedef bool (*ff_read_fn)(void *,uint32_t,void *,uint32_t);
typedef bool (*ff_write_fn)(void *,uint32_t,const void *,uint32_t);
typedef struct {void *ctx;ff_read_fn read;ff_write_fn write;} ff_contact_io;
/* Offsets relative to an explicitly assigned native area. No raw physical flash writes. */
typedef enum {FF_CONTACT_UNKNOWN,FF_CONTACT_BLANK,FF_CONTACT_READY,FF_CONTACT_FOREIGN} ff_contact_state;
ff_contact_state ff_contact_probe(const ff_contact_io *io);
bool ff_contact_initialize(const ff_contact_io *io);
bool ff_contact_get(const ff_contact_io *io,uint16_t slot,uint8_t record[24],uint8_t *mode);
bool ff_contact_put(const ff_contact_io *io,uint16_t slot,const uint8_t record[24],uint8_t mode);
bool ff_contact_delete(const ff_contact_io *io,uint16_t slot);
#endif
