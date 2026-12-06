#!/usr/bin/env python3
"""Shared VK2FOX theme for radio and real C UI browser simulator."""
import pathlib,sys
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
p.write_text(s)
