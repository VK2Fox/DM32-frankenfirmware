#!/usr/bin/env python3
"""Minimal branding overlay for the new donor base. Preserve its mode-aware UI and splash reader."""
import pathlib,sys
from generate_fox_logo import generate
root=pathlib.Path(sys.argv[1]);p=root/"core/ui/ui_screens.c";s=p.read_text()
# Replace only the renderer body, not surrounding donor splash helpers.
def body(name,new):
 global s
 start=s.index(name);a=s.index("{",start);depth=1;i=a+1
 while depth and i<len(s):
  depth+=(s[i]=="{")-(s[i]=="}");i+=1
 if depth:raise RuntimeError("Unbalanced function")
 s=s[:a]+new+s[i:]
generate(pathlib.Path(__file__).resolve().parents[1]/"web-suite/frankenfox.svg",p.parent/"vk_logo.h")
marker="static void draw_mark(int cx, int cy, int r)"
if s.count(marker)!=1:raise RuntimeError("Donor logo renderer changed")
s=s.replace(marker,'#include "vk_logo.h"\n'+marker)
body(marker,"""{
 for(int dy=-r;dy<r;dy++)for(int dx=-r;dx<r;dx++){
  unsigned x=(unsigned)(dx+r)*128u/(2u*r),y=(unsigned)(dy+r)*128u/(2u*r);
  unsigned i=y*128u+x;uint8_t b=vk_logo_pixels[i/2u],c=(i&1u)?b&15u:b>>4;
  if(c)gfx_pixel(cx+dx,cy+dy,gfx_bpp()==1?ui_col.fg:vk_logo_palette[c]);
 }
}""")
# Old mark_color may be unused after replacement; retain it for attribution without warnings.
s=s.replace("static int mark_color(","static __attribute__((unused)) int mark_color(")
if 'static int draw_wordmark(' in s:
 body("static int draw_wordmark(","""{
 const char *word="VK2FOX";
 gfx_text(f,(gfx_width()-gfx_text_width(f,word))/2,y,word,ui_col.fg);
 return f->h;
}""")
s=s.replace('const char *word = "RadioFoundry";','const char *word = "VK2FOX";')
s=s.replace('[UI_ACCENT_DEFAULT] = RGB565(216, 216, 216),','[UI_ACCENT_DEFAULT] = RGB565(85, 216, 220),')
s=s.replace('ui_col.bg = RGB565(0, 0, 0);\n\t\tui_col.fg = RGB565(255, 255, 255);\n\t\tui_col.dim = RGB565(168, 168, 168);','ui_col.bg = RGB565(9, 15, 25);\n\t\tui_col.fg = RGB565(232, 241, 250);\n\t\tui_col.dim = RGB565(161, 181, 201);')
# The donor's Black/orange palette inherits the base dark background.
# Restore pure black explicitly for that theme; otherwise navy leaks into it.
old="if (ui_theme == UI_THEME_BLACK_ORANGE) {\n\t\tui_col.fg = ui_col.tx = ui_col.rx = ui_col.warn = ui_col.priv = RGB565(255, 160, 64);"
if s.count(old)!=1:raise RuntimeError("Black/orange palette marker changed")
s=s.replace(old,old.replace("\n","\n\t\tui_col.bg = RGB565(0, 0, 0);\n",1),1)
p.write_text(s)
