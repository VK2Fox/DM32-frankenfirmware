#!/usr/bin/env python3
"""First hardware-side capacity prerequisite: scalable unread-bank tracking.
Does not increase persistent record counts or change addresses."""
import pathlib, subprocess, sys
root=pathlib.Path(sys.argv[1]).resolve()
p=root/"core/codeplug/codeplug.c"
s=p.read_text()
def replace(old,new,count):
 global s
 if s.count(old)!=count: raise SystemExit("Upstream source mismatch: "+old)
 s=s.replace(old,new)
replace('static uint8_t banks_unread;\n_Static_assert(CH_BANKS <= 8u, "banks_unread");','''static uint8_t banks_unread[(CH_BANKS + 7u) / 8u];
_Static_assert(CH_BANKS > 0 && CH_MAX % CH_PER_BANK == 0, "bank geometry");
static bool any_bank_unread(void)
{
 for (unsigned i = 0; i < sizeof(banks_unread); i++)
  if (banks_unread[i]) return true;
 return false;
}
static void mark_bank_unread(unsigned bank)
{
 banks_unread[bank / 8u] |= (uint8_t)(1u << (bank % 8u));
}''',1)
replace('return (banks_unread & (1u << ((number - 1u) / CH_PER_BANK))) == 0;','unsigned bank = (number - 1u) / CH_PER_BANK;\n\treturn (banks_unread[bank / 8u] & (1u << (bank % 8u))) == 0;',1)
replace('banks_unread |= (uint8_t)(1u << bank);','mark_bank_unread(bank);',2)
replace('banks_unread = 0;','memset(banks_unread, 0, sizeof(banks_unread));',2)
replace('banks_unread != 0','any_bank_unread()',2)
p.write_text(s)
print("Capacity prerequisite applied: scalable unread-bank bitmap; legacy flash layout unchanged.")
