#!/usr/bin/env python3
"""Redirect public navigation, not protocol services, release assets or source provenance."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
repo="https://github.com/VK2Fox/DM32-frankenfirmware"
home="https://hamradio.vk2fox.com.au"
kofi="https://ko-fi.com/vk2fox"
# Preserve licence files, source archives, structured release metadata and backend directory URLs.
# Only rewrite user-facing HTML hyperlinks, not scripts, images or data sources.
def link(m):
 prefix,url,suffix=m.groups()
 if re.match(r"https?://(?:www\.)?ko-fi\.com(?:/|$)",url,re.I):return prefix+kofi+suffix
 if re.match(r"https?://(?:www\.)?github\.com(?:/|$)",url,re.I):
  if re.match(r"https?://github\.com/VK2Fox(?:/|$)",url,re.I):return m.group(0)
  return prefix+(repo+"/issues" if "/issues" in url else repo+"/releases" if "/releases" in url else repo)+suffix
 if re.match(r"https?://",url,re.I) and not url.startswith(home):return prefix+home+suffix
 return m.group(0)
# Reuse the actual CPS footer card markup/classes; use the same appearance on standalone pages.
cards = '<div class="wrap footer-help vk-footer-help"><a class="help-card help-card-support" href="'+kofi+'" target="_blank" rel="noopener"><span class="help-card-icon support-cup" aria-hidden="true">☕</span><span><strong>Support on Ko-fi</strong><span class="small muted">Support VK2FOX development</span></span></a><a class="help-card" href="'+repo+'" target="_blank" rel="noopener"><span class="icon icon-github help-card-icon" aria-hidden="true"></span><span><strong>GitHub</strong><span class="small muted">Source, releases and issues</span></span></a></div>'
credits = '<p class="vk-footer-credit">Based on the work of RadioFoundry, W2WFP RadioWorks, Open25-DM32 and DM32-NXDN-P25 contributors. Original copyright and licence notices apply.</p>'
css = """<style id="vk-footer-style">
.vk-public-footer{margin:24px auto;padding:12px;max-width:1100px}
.vk-footer-help{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.vk-footer-help .help-card{display:flex;align-items:center;gap:14px;padding:16px;border:1px solid #2b3c50;border-radius:12px;background:#131e2d;color:#e8f1fa;text-decoration:none}
.vk-footer-help .help-card:hover{border-color:#55d8dc}
.vk-footer-help .help-card-icon{font-size:26px;flex:none;width:32px;text-align:center}
.vk-footer-help .icon-github:empty:before{content:"";display:inline-block;width:28px;height:28px;background:currentColor;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 .75a11.25 11.25 0 0 0-3.56 21.92c.56.1.77-.24.77-.54v-2.1c-3.13.68-3.79-1.33-3.79-1.33-.51-1.3-1.25-1.65-1.25-1.65-1.02-.7.08-.69.08-.69 1.13.08 1.72 1.16 1.72 1.16 1 1.72 2.62 1.22 3.26.93.1-.73.39-1.22.71-1.5-2.5-.28-5.13-1.25-5.13-5.56 0-1.23.44-2.23 1.16-3.02-.12-.28-.5-1.43.11-2.98 0 0 .95-.3 3.1 1.15a10.8 10.8 0 0 1 5.64 0c2.15-1.45 3.1-1.15 3.1-1.15.61 1.55.23 2.7.11 2.98.72.79 1.16 1.79 1.16 3.02 0 4.32-2.63 5.27-5.14 5.55.4.35.76 1.03.76 2.08v3.11c0 .3.2.65.78.54A11.25 11.25 0 0 0 12 .75Z'/%3E%3C/svg%3E") center/contain no-repeat}
.vk-footer-help .small{display:block;font-size:.8rem;color:#a1b5c9;margin-top:3px}
.vk-footer-credit{text-align:center;font-size:.75rem;color:inherit;opacity:.7;margin:14px 0}
</style>"""
footer='<footer class="vk-public-footer">'+cards+credits+'</footer>'

for p in root.rglob("*.html"):
 s=p.read_text(encoding="utf-8")
 # Existing upstream donation and analytics widgets must not load under our branding.
 s=re.sub(r'<script\b[^>]*\bsrc=["\'][^"\']*(?:ko-fi|kofi|visit-counter)[^"\']*["\'][^>]*>\s*</script>','',s,flags=re.I)
 s=re.sub(r'(<a\b[^>]*?\bhref\s*=\s*["\'])(https?://[^"\']+)(["\'])',link,s,flags=re.I)
 # Acknowledgement text stays accurate, but no clickable upstream author links.
 for label in ("RadioFoundry","the RadioFoundry authors","W2WFP RadioWorks","DM32 NXDN/P25"):
  s=re.sub(r'<a\b[^>]*>'+re.escape(label)+r'</a>',label,s,flags=re.I)
 s=re.sub(r'<section class="vk-credits"[^>]*>.*?</section>','',s,flags=re.S)
 # Remove the original footer's duplicate text links/cards, retaining non-link
 # metadata and licence text by keeping its footer-row content as plain text.
 def old_footer(m):
  body=m.group(0)
  body=re.sub(r'<div class="wrap footer-help">.*?</div>', '', body, count=1, flags=re.S)
  body=re.sub(r'<a\b[^>]*>(.*?)</a>',r'\1',body,flags=re.S|re.I)
  return re.sub(r'</footer>',credits+'</footer>',body,count=1,flags=re.I)
 if re.search(r'<footer class="site-footer">',s):
  s=re.sub(r'<footer class="site-footer">.*?</footer>',old_footer,s,count=1,flags=re.S)
  s=s.replace('<footer class="site-footer">','<footer class="site-footer">'+cards,1)
 elif re.search(r'</body\s*>',s,re.I) and not re.search(r'<meta[^>]*http-equiv=["\']refresh',s,re.I):
  s=re.sub(r'</body\s*>',lambda _:footer+'</body>',s,count=1,flags=re.I)
 # Route duplicate static GitHub/Ko-fi references to the footer cards. Preserve
 # functional issue/release deep links (including generated report links).
 s=re.sub(r'(<a\b[^>]*\bhref=["\'])(?:https://github\.com/VK2Fox/DM32-frankenfirmware|https://ko-fi\.com/vk2fox)(["\'][^>]*>)(.*?)</a>',lambda m: m.group(3) if 'help-card' not in m.group(1) else m.group(0),s,flags=re.S|re.I)
 if 'vk-footer-help' in s:s=s.replace('</head>',css+'</head>',1) if '</head>' in s else css+s

 p.write_text(s,encoding="utf-8")
# Rewrite explicit dynamic public URLs only in JS. Keep raw/download/API URLs used by transports.
for p in root.rglob("*.js"):
 s=p.read_text(encoding="utf-8")
 s=re.sub(r'https?://(?:www\.)?ko-fi\.com/[A-Za-z0-9_.-]+',kofi,s,flags=re.I)
 s=re.sub(r'https://github\.com/(?:w2wfp/radioworks|RadioFoundry/RadioFoundry|donttellmeimcute/DM32-nxdn-p25|tylerwatt12/Open25-DM32)(?:/issues(?:/new)?|/discussions|/releases)?(?=["\x27\x60\s<])',lambda m:repo+("/issues/new" if m.group().endswith("/issues/new") else "/issues" if m.group().endswith("/issues") else "/releases" if m.group().endswith("/releases") else ""),s,flags=re.I)
 p.write_text(s,encoding="utf-8")
print("VK2FOX public links and acknowledgements applied")
