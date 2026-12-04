#!/usr/bin/env python3
"""Expose a non-destructive native-area status and alpha identity on the DM32."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"core/codeplug/codeplug.c"
s=p.read_text()
marker="static const ff_contact_io ext_io={NULL,ext_read,ext_write};"
assert s.count(marker)==1
s=s.replace(marker,marker+'''
/* Read-only engineering diagnostic: never claims or writes the native area. */
unsigned codeplug_extension_header_status(void)
{
 uint8_t b[16];
 static const uint8_t expected[16]={'O','D','R','N','F','F','C','T',1,0,32,0,0x20,0x4e,0,0};
 storage_lock();
 bool ok=ext_read(NULL,0,b,sizeof b);
 storage_unlock();
 if(!ok)return 0;
 if(!memcmp(b,expected,sizeof b))return 2;
 for(unsigned i=0;i<sizeof b;i++)if(b[i]!=0xff)return 3;
 return 1; /* Header erased only: not proof that the entire region is blank. */
}
''')
p.write_text(s)
h=root/"core/codeplug/codeplug.h"
h.write_text(h.read_text()+'\n#ifdef FF_DM32_CONTACT_TEST\nunsigned codeplug_extension_header_status(void);\n#endif\n')
p=root/"core/ui/ui_menus.c"
s=p.read_text()
marker='sb_u32(&b, codeplug_channel_count(), 1);'
assert s.count(marker)==1
s=s.replace(marker,marker+'''
#ifdef FF_DM32_CONTACT_TEST
  sb_str(&b, "\\nContacts: 1024\\nExt header: ");
  switch(codeplug_extension_header_status()){
  case 1: sb_str(&b, "erased"); break;
  case 2: sb_str(&b, "FFCT v1"); break;
  case 3: sb_str(&b, "other data"); break;
  default: sb_str(&b, "unreadable"); break;
  }
  sb_str(&b, "\\nExtension read-only test");
#endif
''')
marker='sb_str(&b, "RadioFoundry\\n");'
assert s.count(marker)==1
s=s.replace(marker,'''#ifdef FF_DM32_CONTACT_TEST
 sb_str(&b, "VK2FOX 0.0.2-a1\\nBased on RadioFoundry\\n");
#else
 '''+marker+'''
#endif''')
s=s.replace('#define ABOUT_TEXT_MAX (296u +','#define ABOUT_TEXT_MAX (360u +')
p.write_text(s)
print("Engineering alpha identification and read-only codeplug diagnostic installed.")
