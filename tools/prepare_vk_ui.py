#!/usr/bin/env python3
"""Shared VK2FOX theme for radio and real C UI browser simulator."""
import pathlib,sys
from generate_fox_logo import generate
root=pathlib.Path(sys.argv[1])
p=root/"core/ui/ui_screens.c"
s=p.read_text()
def replace(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError("Shared theme marker mismatch: "+a)
 s=s.replace(a,b,1)
replace('[UI_ACCENT_DEFAULT] = RGB565(216, 216, 216),','[UI_ACCENT_DEFAULT] = RGB565(85, 216, 220),')
replace('if (a != UI_ACCENT_DEFAULT) {','if (a != UI_ACCENT_DEFAULT || ui_theme == UI_THEME_DARK) {')
replace('ui_col.bg = RGB565(0, 0, 0);\n\t\tui_col.fg = RGB565(255, 255, 255);\n\t\tui_col.dim = RGB565(168, 168, 168);\n\t\tui_col.line = RGB565(72, 72, 72);','ui_col.bg = RGB565(9, 15, 25);\n\t\tui_col.fg = RGB565(232, 241, 250);\n\t\tui_col.dim = RGB565(161, 181, 201);\n\t\tui_col.line = RGB565(43, 60, 80);')
replace('ui_col.hint_bg = RGB565(32, 32, 32);','ui_col.hint_bg = RGB565(19, 30, 45);')
replace('const char *word = "RadioFoundry";','const char *word = "VK2FOX";')
generate(pathlib.Path(__file__).resolve().parents[1]/"web-suite/frankenfox.svg",p.parent/"vk_logo.h")
# Replace old shape renderer with generated artwork; keep splash layout and owner boot text.
start=s.index("static const color_t ORANGE =")
end=s.index("void ui_draw_splash",start)
s=s[:start]+"""#include "vk_logo.h"
static void draw_mark(int cx,int cy,int r)
{
 for(int dy=-r;dy<r;dy++)for(int dx=-r;dx<r;dx++){
  unsigned x=(unsigned)(dx+r)*128u/(2u*r),y=(unsigned)(dy+r)*128u/(2u*r);
  unsigned i=y*128u+x;uint8_t b=vk_logo_pixels[i/2u],c=(i&1u)?b&15u:b>>4;
  if(c)gfx_pixel(cx+dx,cy+dy,gfx_bpp()==1?ui_col.fg:vk_logo_palette[c]);
 }
}
static int draw_wordmark(const font_t *f,int y)
{
 const char *word="VK2FOX";
 gfx_text(f,(gfx_width()-gfx_text_width(f,word))/2,y,word,ui_col.fg);
 return f->h;
}

"""+s[end:]
replace('gfx_text(wf, x0 + sw, y + (row_h - wf->h) / 2, "Radio", gfx_bpp() == 1 ? ui_col.fg : AMBER);\n\t\tgfx_text(wf, x0 + sw + gfx_text_width(wf, "Radio") + 1, y + (row_h - wf->h) / 2, "Foundry", ui_col.fg);','gfx_text(wf,x0+sw,y+(row_h-wf->h)/2,word,ui_col.fg);')
replace('gfx_bpp() == 1 ? ui_col.fg : ORANGE','ui_col.fg')
# Add centered channel card, dedicated RX/TX lines, and retain real talk/chip/activity functions.
marker="void ui_draw_home(const radio_view_t *v, const ui_state_t *s)"
replace(marker,"""/* Full-size DM32 future-layout home. Native behavior and status rendering stay unchanged. */
static __attribute__((noinline)) void vk_home(const radio_view_t *v,const ui_state_t *s)
{
 ui_layout_t saved=ui_layout;
 ui_layout_t *L=&ui_layout;
 int w=gfx_width();
 char buf[48],fit[48];sbuf_t b;
 const font_t *sm=L->small,*f=L->large;
 int top=L->strip_h;
 int card=top+sm->h+5;
 int talk=card+sm->h+L->large->h+8;
 int chips=talk+L->medium->h;
 int freq=chips+sm->h+7;
 int activity=freq+2*(L->medium->h+2)+5;
 /* Keep space for two native activity rows, including last-heard or warnings. */
 if(activity+L->medium->h+sm->h>L->hint_y){
  draw_place(v,s);draw_talk(v,s->label_first);draw_chips(v,s);draw_activity(v,s);return;
 }
 sb_init(&b,buf,sizeof buf);sb_str(&b,v->zone_name);
 gfx_text_fit(sm,buf,w-54,fit,sizeof fit);
 gfx_text(sm,2,top+2,fit,ui_col.dim);
 sb_init(&b,buf,sizeof buf);sb_u32(&b,v->zone_pos+1u,1);sb_chr(&b,'/');sb_u32(&b,v->zone_size,1);
 gfx_text(sm,w-gfx_text_width(sm,buf)-2,top+2,buf,ui_col.dim);
 gfx_round_fill(1,card,w-2,chips+sm->h+2-card,ui_col.hint_bg);
 sb_init(&b,buf,sizeof buf);sb_str(&b,"CH ");sb_u32(&b,v->channel_number,3);
 if(v->temporary)sb_str(&b," *");
 gfx_text(sm,(w-gfx_text_width(sm,buf))/2,card+3,buf,v->temporary?ui_col.warn:ui_col.dim);
 if(gfx_text_width(f,v->ch.name)>w-8)f=L->medium;
 if(gfx_text_width(f,v->ch.name)>w-8)f=sm;
 gfx_text_fit(f,v->ch.name,w-8,fit,sizeof fit);
 gfx_text(f,(w-gfx_text_width(f,fit))/2,card+sm->h+4,fit,ui_col.fg);
 L->talk_y=talk;L->chips_y=chips;
 draw_talk(v,s->label_first);draw_chips(v,s);
 for(int i=0;i<2;i++){
  int y=freq+i*(L->medium->h+2);
  gfx_text(sm,2,y+3,i?"TX":"RX",ui_col.dim);
  sb_init(&b,buf,sizeof buf);
  if(i&&v->ch.rx_only)sb_str(&b,"RX only");else sb_freq(&b,i?v->ch.tx_hz:v->ch.rx_hz);
  gfx_text(L->medium,w-gfx_text_width(L->medium,buf)-2,y,buf,ui_col.fg);
 }
 gfx_hline(0,activity-3,w,ui_col.line);
 L->activity_y=activity;L->activity_h=L->hint_y-activity;
 draw_activity(v,s);
 ui_layout=saved;
}

"""+marker)
replace("draw_home_large(v, s);\n\t} else {","draw_home_large(v, s);\n\t} else if (gfx_width()>=220 && gfx_height()>=310 && ui_theme==UI_THEME_DARK && !v->vfo && !s->entry && v->state==RS_IDLE) {\n\t\tvk_home(v,s);\n\t} else {")
# Keep the exact native list contents; apply card rows only in dark theme.
replace("gfx_fill(0, ry, w, L->row_h, bg);","if(gfx_width()>=220 && ui_theme==UI_THEME_DARK)gfx_round_fill(0,ry+1,w,L->row_h-2,bg);else gfx_fill(0, ry, w, L->row_h, bg);")
replace("if (focus) {\n\t\t\tcolor_t bg = (it.flags & UI_ITEM_EDIT)","if(!focus && gfx_width()>=220 && ui_theme==UI_THEME_DARK)gfx_round_fill(0,ry+1,w,L->row_h-2,ui_col.hint_bg);\n\t\tif (focus) {\n\t\t\tcolor_t bg = (it.flags & UI_ITEM_EDIT)")
p.write_text(s)
