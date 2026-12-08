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
# Modern cards use native drawing paths and preserve the user's other themes/styles.
# Explicitly restrict to the normal portrait dark style; no changes to classic/pink/high contrast.
def insert_before(marker,code):
 global s
 if s.count(marker)!=1:raise RuntimeError("Modern UI marker mismatch: "+marker)
 s=s.replace(marker,code+marker,1)
insert_before("static void draw_home(const radio_view_t *v, const ui_state_t *s)", """static bool vk_modern(void)
{
 if(gfx_bpp()==1 || gfx_width()<220 || gfx_height()<300 || ui_theme!=UI_THEME_DARK)return false;
#if CONFIG_UI_KAWAII
 if(kawaii() || factory_ui_enabled())return false;
#endif
 return true;
}
static void vk_card(int x,int y,int w,int h,color_t c)
{
 if(w<12 || h<12)return;
 gfx_fill(x+3,y,w-6,h,c);
 gfx_fill(x+1,y+2,w-2,h-4,c);
 gfx_fill(x,y+4,w,h-8,c);
}
""")
# Keep the native channel/talk/mode renderers, including their call-sign and mode-specific fields.
# Add frequencies only on conventional transmit-capable digital idle memory channels.
# FM retains its native active-frequency display; trunking retains its live control/traffic state.
# RX-only channels retain the native warning without an extra TX field.
old="\t\tdraw_place(v, s);"
if s.count(old)!=1:raise RuntimeError("Native home branch changed")
s=s.replace(old,"""        if(vk_modern()){
            vk_card(0,ui_layout.channel_y,gfx_width(),ui_layout.chips_y+ui_layout.small->h-ui_layout.channel_y,RGB565(19,30,45));
        }
"""+old,1)
# Locate the activity renderer specifically inside draw_home, not the mode-specific call screens.
a=s.index("static void draw_home(const radio_view_t *v, const ui_state_t *s)")
z=s.index("void ui_draw_home(",a)
home=s[a:z]
old="\t\tdraw_activity(v, s);"
if home.count(old)!=1:raise RuntimeError("Native activity marker changed")
home=home.replace(old,"""        if(vk_modern() && !v->vfo && !s->entry && v->state==RS_IDLE &&
           v->ch.mode!=RADIO_MODE_FM && !v->ch.rx_only && v->ch.tx_hz!=0 &&
#if CONFIG_P25_TRUNK
           v->ch.kind!=CODEPLUG_KIND_P25_TRUNK &&
#endif
#if CONFIG_DMR_TRUNK
           v->t3.sys==0 &&
#endif
           ui_layout.activity_h>=2*(ui_layout.small->h+3)+ui_layout.medium->h+2*ui_layout.small->h+6){
            int ay=ui_layout.activity_y,ah=ui_layout.activity_h;
            int h=ui_layout.small->h+3,w=gfx_width();
            char freq[32];sbuf_t fb;
            vk_card(0,ay,w,2*h,RGB565(19,30,45));
            for(int n=0;n<2;n++){
                sb_init(&fb,freq,sizeof freq);
                sb_freq(&fb,n?v->ch.tx_hz:v->ch.rx_hz);
                gfx_text(ui_layout.small,3,ay+n*h+1,n?"TX":"RX",ui_col.dim);
                gfx_text(ui_layout.small,w-3-gfx_text_width(ui_layout.small,freq),ay+n*h+1,freq,ui_col.fg);
            }
            ui_layout.activity_y+=2*h+3;ui_layout.activity_h-=2*h+3;
            draw_activity(v,s);
            ui_layout.activity_y=ay;ui_layout.activity_h=ah;
        }else draw_activity(v,s);""",1)
s=s[:a]+home+s[z:]
# The donor uses row_h, not the older L->row_h expression.
old="gfx_fill(0, ry, w, row_h, bg);"
if s.count(old)!=1:raise RuntimeError("Native list row changed")
s=s.replace(old,"if(vk_modern())vk_card(0,ry+1,w,row_h-2,bg);else "+old,1)
old="\t\tif (focus) {\n\t\t\tcolor_t bg = (it.flags & UI_ITEM_EDIT)"
if s.count(old)!=1:raise RuntimeError("Native list focus changed")
s=s.replace(old,"\t\tif(!focus && vk_modern())vk_card(0,ry+1,w,row_h-2,RGB565(19,30,45));\n"+old,1)
# Make the standard dark layout genuinely distinct, including the actual 220x310 LCD.
# Use the native centered layout path (with its existing text-fit/temporary marker logic).
a=s.index("static bool centered_home(void)")
z=s.index("}",a)
part=s[a:z]
if "return " not in part:raise RuntimeError("Centered layout marker changed")
part=part.replace("return ","return (gfx_bpp()!=1 && gfx_width()>=220 && gfx_height()>=300 && ui_theme==UI_THEME_DARK && ui_style==UI_STYLE_RADIOFOUNDRY) || ",1)
s=s[:a]+part+s[z:]
# Apply default cyan accent to dark theme without overriding explicitly selected colors.
old="if (a != UI_ACCENT_DEFAULT) {"
if s.count(old)==1:s=s.replace(old,"if (a != UI_ACCENT_DEFAULT || ui_theme == UI_THEME_DARK) {",1)
# Match the original VK palette for the normal dark theme's borders and hint surfaces.
s=s.replace("ui_col.line = RGB565(72, 72, 72);","ui_col.line = ui_theme == UI_THEME_DARK ? RGB565(43,60,80) : RGB565(72,72,72);")
s=s.replace("ui_col.hint_bg = RGB565(32, 32, 32);","ui_col.hint_bg = ui_theme == UI_THEME_DARK ? RGB565(19,30,45) : RGB565(32,32,32);")
# Increase card distinction without moving native controls or adding phantom menu items.
s=s.replace("if(vk_modern())vk_card(0,ry+1,w,row_h-2,bg);else gfx_fill(0, ry, w, row_h, bg);","if(vk_modern()){vk_card(0,ry+1,w,row_h-2,bg);gfx_fill(0,ry+3,3,row_h-6,ui_col.fg);}else gfx_fill(0, ry, w, row_h, bg);")
s=s.replace("vk_card(0,ui_layout.channel_y,gfx_width(),ui_layout.chips_y+ui_layout.small->h-ui_layout.channel_y,RGB565(19,30,45));","vk_card(0,ui_layout.channel_y,gfx_width(),ui_layout.chips_y+ui_layout.small->h-ui_layout.channel_y,RGB565(19,30,45));\n            gfx_hline(3,ui_layout.channel_y-2,gfx_width()-6,ui_col.chnum);")
# The donor's persisted style value zero is Pink. Keep the stored IDs stable,
# but make zero the VK2FOX standard layout (including existing zero records).
# Explicit selections of other themes and styles remain available.
p.write_text(s)
# Swap symbolic style IDs, not storage layout. Native menus and tests use the
# symbols, while old zero-valued settings now select the branded default.
h=p.parent/"ui_screens.h"
# Find the actual enum declaration in the prepared source, not a guessed path.
matches=[]
for q in (root/"core").rglob("*.h"):
 t=q.read_text(errors="replace")
 if "enum { UI_STYLE_PINK, UI_STYLE_RADIOFOUNDRY, UI_STYLE_CENTERED, UI_STYLE_FACTORY, UI_STYLE_COUNT };" in t:matches.append(q)
if len(matches)!=1:raise RuntimeError("Expected exactly one visual-style enum")
q=matches[0];t=q.read_text()
q.write_text(t.replace("enum { UI_STYLE_PINK, UI_STYLE_RADIOFOUNDRY, UI_STYLE_CENTERED, UI_STYLE_FACTORY, UI_STYLE_COUNT };","enum { UI_STYLE_RADIOFOUNDRY, UI_STYLE_PINK, UI_STYLE_CENTERED, UI_STYLE_FACTORY, UI_STYLE_COUNT };"))
# Ensure menu labels match the new semantics; the menu uses a separate values array.
for q in (root/"core/ui").glob("*.c"):
 t=q.read_text()
 # Preserve translation keys and choice order; only change the standard English label.
 t2=t.replace('"RadioFoundry", "Centered Home"','"VK2FOX Modern", "Centered Home"')
 if t2!=t:q.write_text(t2)


