#include "contact_db.h"
#include <string.h>
static uint32_t le32(const uint8_t *p) {
 return (uint32_t)p[0] | (uint32_t)p[1]<<8 | (uint32_t)p[2]<<16 | (uint32_t)p[3]<<24;
}
uint32_t ff_crc32(uint32_t crc, const uint8_t *p, size_t n) {
 crc=~crc;
 while(n--) { crc ^= *p++; for(unsigned i=0;i<8;i++) crc=(crc>>1)^((0u-(crc&1u))&0xedb88320u); }
 return ~crc;
}
ff_status ff_contact_open(ff_contact_db *db, ff_read_fn read, void *ctx, uint32_t length) {
 uint8_t h[32], b[240]; uint32_t crc=0;
 if(!db) return FF_FORMAT;
 memset(db,0,sizeof *db);
 if(!read || length<32) return FF_FORMAT;
 if(!read(ctx,0,h,sizeof h)) return FF_IO;
 if(memcmp(h,"FFC1",4)||le32(h+4)!=1||le32(h+12)!=24||le32(h+20)!=ff_crc32(0,h,20)) return FF_FORMAT;
 uint32_t count=le32(h+8);
 if(!count || count>(length-32)/24 || count*24!=length-32) return FF_FORMAT;
 for(uint32_t off=32;off<length;) {
  uint32_t n=length-off; if(n>sizeof b)n=sizeof b;
  if(!read(ctx,off,b,n)) return FF_IO;
  crc=ff_crc32(crc,b,n); off+=n;
 }
 if(crc!=le32(h+16)) return FF_FORMAT;
 db->read=read; db->ctx=ctx; db->capacity=count; return FF_OK;
}
ff_status ff_contact_get(const ff_contact_db *db,uint32_t slot,uint8_t out[24]) {
 if(!db||!db->read||!out||!slot||slot>db->capacity) return FF_RANGE;
 if(!db->read(db->ctx,32+(slot-1)*24,out,24)) return FF_IO;
 for(unsigned i=0;i<24;i++)if(out[i]!=255)return FF_OK;
 return FF_EMPTY;
}
