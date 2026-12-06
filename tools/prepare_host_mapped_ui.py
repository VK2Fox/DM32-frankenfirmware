#!/usr/bin/env python3
"""Apply the same mapped contact UI changes to the host UI, backed by synthetic data."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"core/ui/ui_menus.c"
s=p.read_text()
def patch(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError("Host UI marker mismatch: "+a)
 s=s.replace(a,b,1)
patch("static uint16_t contacts_raw_count(void) { return CODEPLUG_CONTACTS_MAX; }","static uint16_t contacts_raw_count(void) { return codeplug_contact_slots(); }")
patch("#define SHARE_TYPED\tCODEPLUG_CONTACTS_MAX","#define SHARE_TYPED\t(codeplug_contact_slots())")
patch("bool read = codeplug_contacts_each(ct_scan, &sc);","bool read = codeplug_legacy_contacts_each(ct_scan, &sc);")
patch("static void contacts_context(uint16_t i)\n{\n\tui_target_t t;","""static void contacts_context(uint16_t i)
{
 if(i<ui_filter_count() && !contacts_is_new(i) && ui_filter_raw(i)-CONTACTS_NEW+1u>CODEPLUG_CONTACTS_MAX){
  ui_toast("Extended contact: select to talk");
  return;
 }
 ui_target_t t;""")
patch("sb_u32(&b, codeplug_channel_count(), 1);",'''sb_u32(&b, codeplug_channel_count(), 1);
 sb_str(&b,"\\nContact slots: ");
 sb_u32(&b,codeplug_contact_slots(),1);
 sb_str(&b,"\\nExt header: FFCT v1\\nDMR extension mapped");''')
patch('sb_str(&b, "RadioFoundry\\n");','sb_str(&b, "VK2FOX 0.0.5-alpha\\nBased on RadioFoundry\\n");')
s=s.replace('#define ABOUT_TEXT_MAX (296u +','#define ABOUT_TEXT_MAX (360u +')
p.write_text(s)
h=root/"core/codeplug/codeplug.h"
h.write_text(h.read_text()+'\nuint16_t codeplug_contact_slots(void);\nbool codeplug_legacy_contacts_each(codeplug_contact_fn fn,void *ctx);\n')
p=root/"tests/host/sim/ui_sim.c"
s=p.read_text()
patch("bool codeplug_contact(uint16_t index, contact_t *out)\n{",'''uint16_t codeplug_contact_slots(void){return 20000;}
bool codeplug_contact(uint16_t index, contact_t *out)
{
 if(index>1024){
  if(index>20000)return false;
  if(index!=1025 && index!=20000 && (full_contacts==0 || index>full_contacts || index%3==0))return false;
  memset(out,0,sizeof *out);
  out->id=100000u+index;out->type=CONTACT_GROUP;
  snprintf(out->name,sizeof out->name,"Extended %u",(unsigned)index);
  return true;
 }
''')
patch("bool codeplug_contacts_each(codeplug_contact_fn fn, void *ctx)\n{","static bool host_contacts_each(codeplug_contact_fn fn,void *ctx,uint16_t max)\n{")
patch("for (uint16_t i = 1; i <= CODEPLUG_CONTACTS_MAX; i++) {\n\t\tif (!fn(i, codeplug_contact(i, &c) ? &c : NULL, ctx))","for (uint16_t i = 1; i <= max; i++) {\n\t\tif (!fn(i, codeplug_contact(i, &c) ? &c : NULL, ctx))")
patch("uint16_t codeplug_contact_find_index(uint32_t id, bool group, contact_t *out)","""bool codeplug_contacts_each(codeplug_contact_fn fn,void *ctx){return host_contacts_each(fn,ctx,20000);}
bool codeplug_legacy_contacts_each(codeplug_contact_fn fn,void *ctx){return host_contacts_each(fn,ctx,1024);}
uint16_t codeplug_contact_find_index(uint32_t id, bool group, contact_t *out)""")
patch("id != 0 && i <= CODEPLUG_CONTACTS_MAX","id != 0 && i <= 20000")
p.write_text(s)
