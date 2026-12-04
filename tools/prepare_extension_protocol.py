#!/usr/bin/env python3
"""Add a bounded engineering extension transfer protocol, not a legacy CPS capacity change."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"core/cps/cps_openfw.c"
s=p.read_text()
def patch(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("Unexpected CPS marker: "+old)
 s=s.replace(old,new)
patch("static int needed(void)",'''#ifdef FF_DM32_CONTACT_TEST
/* D F3 op: separate engineering namespace. Never writes legacy codeplug addresses.
 * Reply is fixed 30 bytes: D F3 op status, slot BE, mode, raw 24-byte contact (31 bytes total).
 */
static void ff_contact_command(size_t n)
{
 uint8_t out[31]={ 'D',0xF3,n>2?req[2]:0,0 };
 unsigned op=out[2];
 if(n==3 && op==0){
  out[3]=1;out[4]=1;out[5]=(uint8_t)codeplug_extension_header_status();
  out[6]=0x4e;out[7]=0x20; /* capacity 20000 BE */
 }else if(n==7 && op==1 && programming && sector==NULL && memcmp(req+3,"FFCT",4)==0){
  out[3]=codeplug_extension_initialize()?1:0;
 }else if(n==5 && op==2){
  uint16_t slot=be16(req+3);
  out[4]=req[3];out[5]=req[4];
  out[3]=codeplug_extension_read(slot,out+7,out+6)?1:0;
 }else if(n==34 && op==3 && programming && sector==NULL && memcmp(req+30,"FFCT",4)==0){
  uint16_t slot=be16(req+3);uint8_t mode=req[5];const uint8_t *r=req+6;
  /* Raw record validation: printable nonempty name, group type, BCD ID and bounded mode. */
  bool valid=mode>=1&&mode<=3&&r[0]>=32&&r[0]<=126&&r[20]==0&&r[21]==0&&r[22]==0&&r[23]==1;
  uint32_t id=0;bool pad=false;
  for(unsigned i=0;i<16;i++){if(r[i]==255)pad=true;else if(pad||r[i]<32||r[i]>126)valid=false;}
  for(unsigned i=16;i<20;i++){unsigned hi=r[i]>>4,lo=r[i]&15;if(hi>9||lo>9)valid=false;id=id*100+hi*10+lo;}
  if(id==0||id>(mode==1?0xffffffu:65535u))valid=false;
  out[4]=req[3];out[5]=req[4];
  if(valid && codeplug_extension_write(slot,r,mode)){
   uint8_t check[24],m=0;
   if(codeplug_extension_read(slot,check,&m)&&m==mode&&memcmp(check,r,24)==0)out[3]=1;
  }
 }
 send(out,sizeof out);
}
#endif
static int needed(void)''')
patch("default:\t// D (our data service host commands: not on this radio yet), anything else",'''#ifdef FF_DM32_CONTACT_TEST
 case 'D':
  if(req_len<2)return 0;
  if(req[1]!=0xF3)return -1;
  if(req_len<3)return 0;
  switch(req[2]){case 0:return 3;case 1:return 7;case 2:return 5;case 3:return 34;default:return 3;}
#endif
 default: // other data service host commands''')
patch("case 'D': {",'''case 'D': {
#ifdef FF_DM32_CONTACT_TEST
  if(n>=2 && req[1]==0xF3){ff_contact_command(n);break;}
#endif''')
p.write_text(s)
p=root/"core/ui/ui_menus.c"
s=p.read_text().replace("VK2FOX 0.0.2-a1","VK2FOX 0.0.3-alpha").replace("Extension read-only test","Extension serial test")
p.write_text(s)
