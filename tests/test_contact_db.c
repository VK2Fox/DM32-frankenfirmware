#include "contact_db.h"
#include <assert.h>
#include <stdio.h>
static int read_file(void *ctx,uint32_t off,void *out,size_t n) {
 FILE *f=ctx; return fseek(f,(long)off,SEEK_SET)==0&&fread(out,1,n,f)==n;
}
int main(int argc,char **argv) {
 assert(argc==2);
 FILE *f=fopen(argv[1],"r+b"); assert(f);
 assert(fseek(f,0,SEEK_END)==0); long len=ftell(f); assert(len>0);
 ff_contact_db db; uint8_t r[24];
 assert(ff_contact_open(&db,read_file,f,(uint32_t)len)==FF_OK);
 assert(db.capacity==20000);
 assert(ff_contact_get(&db,1,r)==FF_OK&&r[0]==42);
 assert(ff_contact_get(&db,1024,r)==FF_OK&&r[0]==99);
 assert(ff_contact_get(&db,1025,r)==FF_EMPTY);
 assert(ff_contact_get(&db,20000,r)==FF_EMPTY);
 assert(ff_contact_get(&db,20001,r)==FF_RANGE);
 assert(ff_contact_get(&db,0,r)==FF_RANGE);
 assert(fseek(f,32,SEEK_SET)==0&&fputc(1,f)!=EOF&&fflush(f)==0);
 assert(ff_contact_open(&db,read_file,f,(uint32_t)len)==FF_FORMAT);
 assert(ff_contact_get(&db,1,r)==FF_RANGE);
 fclose(f); return 0;
}
