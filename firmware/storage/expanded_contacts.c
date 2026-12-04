#include "expanded_contacts.h"
#include <string.h>
/* ODRN magic is upstream's native-area ownership marker; distinct FFCT subtype. */
static const uint8_t header[16]={'O','D','R','N','F','F','C','T',1,0,32,0,0x20,0x4e,0,0};
_Static_assert(FF_CONTACT_HEADER+(FF_CONTACT_MAX-FF_CONTACT_LEGACY)*FF_CONTACT_EXT_RECORD<=FF_CONTACT_REGION,"contact region overflow");
static bool erased(const uint8_t *p,unsigned n){while(n--)if(*p++!=0xff)return false;return true;}
static uint32_t address(uint16_t slot){return FF_CONTACT_HEADER+(uint32_t)(slot-FF_CONTACT_LEGACY-1u)*FF_CONTACT_EXT_RECORD;}
static bool valid(uint16_t slot){return slot>FF_CONTACT_LEGACY&&slot<=FF_CONTACT_MAX;}
ff_contact_state ff_contact_probe(const ff_contact_io *io){
 uint8_t b[256];if(!io||!io->read||!io->read(io->ctx,0,b,16))return FF_CONTACT_UNKNOWN;
 if(!memcmp(b,header,16))return FF_CONTACT_READY;
 if(!erased(b,16))return FF_CONTACT_FOREIGN;
 for(uint32_t a=0;a<FF_CONTACT_REGION;a+=sizeof b){if(!io->read(io->ctx,a,b,sizeof b))return FF_CONTACT_UNKNOWN;if(!erased(b,sizeof b))return FF_CONTACT_FOREIGN;}
 return FF_CONTACT_BLANK;
}
bool ff_contact_initialize(const ff_contact_io *io){
 if(!io||!io->write||ff_contact_probe(io)!=FF_CONTACT_BLANK)return false;
 return io->write(io->ctx,0,header,sizeof header)&&ff_contact_probe(io)==FF_CONTACT_READY;
}
static bool ready(const ff_contact_io *io){uint8_t b[16];return io&&io->read&&io->read(io->ctx,0,b,sizeof b)&&!memcmp(b,header,sizeof b);}
bool ff_contact_get(const ff_contact_io *io,uint16_t slot,uint8_t record[24],uint8_t *mode){
 uint8_t b[32];if(!valid(slot)||!record||!mode||!ready(io)||!io->read(io->ctx,address(slot),b,sizeof b)||b[0]==0xff||b[24]>3)return false;
 memcpy(record,b,24);*mode=b[24];return true;
}
bool ff_contact_put(const ff_contact_io *io,uint16_t slot,const uint8_t record[24],uint8_t mode){
 uint8_t b[32];if(!valid(slot)||!record||record[0]==0xff||mode>3||!ready(io)||!io->write)return false;
 memset(b,0xff,sizeof b);memcpy(b,record,24);b[24]=mode;
 return io->write(io->ctx,address(slot),b,sizeof b);
}
bool ff_contact_delete(const ff_contact_io *io,uint16_t slot){
 uint8_t b[32];if(!valid(slot)||!ready(io)||!io->write)return false;
 memset(b,0xff,sizeof b);return io->write(io->ctx,address(slot),b,sizeof b);
}
