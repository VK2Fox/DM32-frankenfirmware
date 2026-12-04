#!/usr/bin/env python3
"""DM32 extension integration, explicitly experimental; legacy CPS limit retained."""
import pathlib,sys,shutil
root=pathlib.Path(sys.argv[1])
project=pathlib.Path(__file__).resolve().parents[1]
p=root/"core/codeplug/codeplug.c"
s=p.read_text()
def patch(old,new,count=1):
 global s
 if s.count(old)!=count: raise RuntimeError("Source mismatch: "+old)
 s=s.replace(old,new)
shutil.copy2(project/"firmware/storage/expanded_contacts.h",p.parent/"expanded_contacts.h")
shutil.copy2(project/"firmware/storage/expanded_contacts.c",p.parent/"expanded_contacts.c")
patch('static bool flash_write(uint32_t addr, const void *buf, uint32_t len)\n{\n\treturn storage_write(addr, buf, len);\n}', '''static bool flash_write(uint32_t addr, const void *buf, uint32_t len)
{
 return storage_write(addr, buf, len);
}
#ifdef FF_DM32_CONTACT_TEST
#include "expanded_contacts.h"
static bool ext_read(void *ctx,uint32_t off,void *buf,uint32_t len)
{
 (void)ctx;
 const hal_flash_map_t *m=storage_map();
 return m && m->native_addr==0xF00000u && m->native_size==FF_CONTACT_REGION &&
        off<=m->native_size && len<=m->native_size-off && flash_read(m->native_addr+off,buf,len);
}
static bool ext_write(void *ctx,uint32_t off,const void *buf,uint32_t len)
{
 (void)ctx;
 const hal_flash_map_t *m=storage_map();
 return m && m->native_addr==0xF00000u && m->native_size==FF_CONTACT_REGION &&
        off<=m->native_size && len<=m->native_size-off && storage_ready() &&
        flash_write(m->native_addr+off,buf,len);
}
static const ff_contact_io ext_io={NULL,ext_read,ext_write};
/* No automatic initialization or physical writes. Explicit test API only. */
bool codeplug_extension_read(uint16_t slot,uint8_t record[24],uint8_t *mode)
{
 storage_lock();
 bool ok=ff_contact_get(&ext_io,slot,record,mode);
 storage_unlock();
 return ok;
}
bool codeplug_extension_initialize(void)
{
 storage_lock();
 bool ok=storage_ready() && ff_contact_initialize(&ext_io);
 storage_unlock();
 return ok;
}
bool codeplug_extension_write(uint16_t slot,const uint8_t record[24],uint8_t mode)
{
 storage_lock();
 bool ok=ff_contact_put(&ext_io,slot,record,mode);
 storage_unlock();
 return ok;
}
#endif''')
p.write_text(s)
h=root/"core/codeplug/codeplug.h"
s=h.read_text()
s+='\n#ifdef FF_DM32_CONTACT_TEST\n/* Engineering-only API, not exposed through legacy CPS. */\nbool codeplug_extension_read(uint16_t slot,uint8_t record[24],uint8_t *mode);\nbool codeplug_extension_initialize(void);\nbool codeplug_extension_write(uint16_t slot,const uint8_t record[24],uint8_t mode);\n#endif\n'
h.write_text(s)
b=root/"boards/dm32/board.mk"
b.write_text(b.read_text()+'\nMCU_DEFS += -DFF_DM32_CONTACT_TEST=1\n')
print("DM32 native-region guarded contact adapter applied; no automatic writes.")
