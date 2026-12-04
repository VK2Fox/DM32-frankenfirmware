#include "../firmware/storage/expanded_contacts.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
static uint8_t mem[FF_CONTACT_REGION];static unsigned writes;static bool fail;
static bool rd(void *ctx,uint32_t a,void *b,uint32_t n){(void)ctx;if(fail||a>sizeof mem||n>sizeof mem-a)return false;memcpy(b,mem+a,n);return true;}
static bool wr(void *ctx,uint32_t a,const void *b,uint32_t n){(void)ctx;if(fail||a>sizeof mem||n>sizeof mem-a)return false;memcpy(mem+a,b,n);writes++;return true;}
int main(void){ff_contact_io io={0,rd,wr};uint8_t r[24]={1},out[24],mode;
 memset(mem,255,sizeof mem);assert(ff_contact_probe(&io)==FF_CONTACT_BLANK);
 mem[sizeof mem-1]=0;assert(!ff_contact_initialize(&io)&&writes==0);mem[sizeof mem-1]=255;
 assert(ff_contact_initialize(&io));assert(!ff_contact_initialize(&io));assert(!ff_contact_put(&io,1024,r,1));assert(!ff_contact_put(&io,20001,r,1));
 for(unsigned i=1025;i<=20000;i++){r[1]=(uint8_t)i;assert(ff_contact_put(&io,i,r,i%4));}
 for(unsigned i=1025;i<=20000;i++){assert(ff_contact_get(&io,i,out,&mode));assert(out[1]==(uint8_t)i&&mode==i%4);}
 assert(ff_contact_delete(&io,1025));assert(!ff_contact_get(&io,1025,out,&mode));assert(ff_contact_get(&io,1026,out,&mode));
 fail=true;assert(!ff_contact_put(&io,20000,r,1));assert(ff_contact_probe(&io)==FF_CONTACT_UNKNOWN);puts("18,976 extension slots verified");}
