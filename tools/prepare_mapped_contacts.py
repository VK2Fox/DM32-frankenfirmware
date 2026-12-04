#!/usr/bin/env python3
"""Map native extension records into the existing DMR contact list, without changing legacy layout."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"core/codeplug/codeplug.c"
s=p.read_text()
def patch(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("Mapping marker mismatch: "+old)
 s=s.replace(old,new,1)
patch("bool codeplug_contact(uint16_t index, contact_t *out)","""uint16_t codeplug_contact_slots(void)
{
 return contacts_shown() && codeplug_extension_header_status()==2 ? FF_CONTACT_MAX : CONTACT_COUNT;
}
bool codeplug_contact(uint16_t index, contact_t *out)""")
patch("uint8_t r[CONTACT_SIZE];\n\tstorage_lock();\n\tbool ok = contacts_shown()", """uint8_t r[CONTACT_SIZE];
 if(index>CONTACT_COUNT){
  uint8_t mode=0;
  return contacts_shown() && codeplug_extension_read(index,r,&mode) && mode==1 && contact_decode(r,out);
 }
 storage_lock();
 bool ok = contacts_shown()""")
# Legacy scan remains exactly 1024 slots; append a bounded block scan only for owned extension.
patch("bool codeplug_contacts_each(codeplug_contact_fn fn, void *ctx)", """/* Legacy iterator remains available for editing and free-slot allocation. */
static bool contacts_each_impl(codeplug_contact_fn fn, void *ctx, bool extension)""")
patch("\treturn ok;\n}\n\nbool codeplug_set_contact", """ if(ok && go && extension && codeplug_contact_slots()>CONTACT_COUNT){
  /* Small stack block, no large RAM index. Read every native slot at most once.
   * Non-DMR records are deliberately omitted from DMR selection.
   */
  uint8_t block[8*FF_CONTACT_EXT_RECORD];
  for(uint32_t first=CONTACT_COUNT+1u;first<=FF_CONTACT_MAX && go;first+=8u){
   unsigned n=FF_CONTACT_MAX-first+1u;
   if(n>8u)n=8u;
   storage_lock();
   ok=ext_read(NULL,FF_CONTACT_HEADER+(first-CONTACT_COUNT-1u)*FF_CONTACT_EXT_RECORD,block,n*FF_CONTACT_EXT_RECORD);
   if(ok)for(unsigned j=0;j<n && go;j++){
    const uint8_t *raw=block+j*FF_CONTACT_EXT_RECORD;
    bool have=raw[24]==1 && contact_decode(raw,&c);
    go=fn((uint16_t)(first+j),have?&c:NULL,ctx);
   }
   storage_unlock();
   if(!ok)break;
  }
 }
 return ok;
}
bool codeplug_contacts_each(codeplug_contact_fn fn, void *ctx)
{
 return contacts_each_impl(fn,ctx,true);
}
bool codeplug_legacy_contacts_each(codeplug_contact_fn fn, void *ctx)
{
 return contacts_each_impl(fn,ctx,false);
}

bool codeplug_set_contact""")
# Do not expose extension records to legacy keypad editing functions.
p.write_text(s)
h=root/"core/codeplug/codeplug.h"
h.write_text(h.read_text()+'\n#ifdef FF_DM32_CONTACT_TEST\nuint16_t codeplug_contact_slots(void);\nbool codeplug_legacy_contacts_each(codeplug_contact_fn fn,void *ctx);\n#endif\n')
p=root/"core/ui/ui_menus.c"
s=p.read_text()
patch("static uint16_t contacts_raw_count(void) { return CODEPLUG_CONTACTS_MAX; }","static uint16_t contacts_raw_count(void) { return codeplug_contact_slots(); }")
patch("#define SHARE_TYPED\tCODEPLUG_CONTACTS_MAX","#define SHARE_TYPED\t(codeplug_contact_slots())")
patch("bool read = codeplug_contacts_each(ct_scan, &sc);","bool read = codeplug_legacy_contacts_each(ct_scan, &sc);")
# Prevent the contact action editor from treating a native slot as a legacy editable record.
patch("static void contacts_context(uint16_t i)\n{\n\tui_target_t t;","""static void contacts_context(uint16_t i)
{
 if(i<ui_filter_count() && !contacts_is_new(i) && ui_filter_raw(i)-CONTACTS_NEW+1u>CODEPLUG_CONTACTS_MAX){
  ui_toast("Extended contact: select to talk");
  return;
 }
 ui_target_t t;""")
patch('sb_str(&b, "\\nContacts: 1024\\nExt header: ");','sb_str(&b, "\\nContact slots: ");\n sb_u32(&b,codeplug_contact_slots(),1);\n sb_str(&b,"\\nExt header: ");')
s=s.replace("VK2FOX 0.0.3-alpha","VK2FOX 0.0.4-alpha").replace("Extension serial test","DMR extension mapped")
p.write_text(s)
print("Mapped DMR native contacts to existing contact search and selection; legacy writes unchanged.")
