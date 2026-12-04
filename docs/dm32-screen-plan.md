# DM32 screen and navigation plan

Target: 240 x 320 ST7789 display, original safe-area insets and existing keypad navigation.
Home: status strip, zone, large channel name, RX/TX or mode-specific destination, mode/battery/signal indicators.
Contacts menu: Private contacts / DMR talkgroups / P25 talkgroups / NXDN talkgroups / RX group lists / Caller ID lookup. D-STAR, YSF, M17 are network directory destinations until actual encoding and modem support exist.
List: mode label and count, search by numeric ID or name, paged results, selected row, soft key hints. No allocation of a 20,000-item RAM array; bounded pages and flash-backed searches.
Select only mode-compatible records. Display TG ID and name, timeslot only for DMR. Duplicate IDs from different networks require explicit network context in CPS; do not silently assign an ambiguous network.
Bench tests: screen clipping, contrast, keypad/encoder actions, search latency, slot 1024/1025/20000, power cycle, recovery, unchanged legacy channel and caller ID data.
This is a design plan, not a rendered or implemented radio UI.
