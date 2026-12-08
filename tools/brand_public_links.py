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
footer='<footer class="vk-public-footer" style="margin:24px auto;padding:12px;text-align:center;font-size:.8rem;opacity:.85"><a href="'+home+'">VK2FOX Ham Hub</a> · <a href="'+repo+'">GitHub</a> · <a href="'+repo+'/issues">Report an issue</a> · <a href="'+kofi+'">Support on Ko-fi</a><p>Based on the work of RadioFoundry, W2WFP RadioWorks, Open25-DM32 and DM32-NXDN-P25 contributors. Original copyright and licence notices apply.</p></footer>'
for p in root.rglob("*.html"):
 s=p.read_text(encoding="utf-8")
 # Existing upstream donation and analytics widgets must not load under our branding.
 s=re.sub(r'<script\b[^>]*\bsrc=["\'][^"\']*(?:ko-fi|kofi|visit-counter)[^"\']*["\'][^>]*>\s*</script>','',s,flags=re.I)
 s=re.sub(r'(<a\b[^>]*?\bhref\s*=\s*["\'])(https?://[^"\']+)(["\'])',link,s,flags=re.I)
 # Acknowledgement text stays accurate, but no clickable upstream author links.
 for label in ("RadioFoundry","the RadioFoundry authors","W2WFP RadioWorks","DM32 NXDN/P25"):
  s=re.sub(r'<a\b[^>]*>'+re.escape(label)+r'</a>',label,s,flags=re.I)
 s=re.sub(r'<section class="vk-credits"[^>]*>.*?</section>','',s,flags=re.S)
 if re.search(r'</body\s*>',s,re.I) and not re.search(r'<meta[^>]*http-equiv=["\']refresh',s,re.I):
  s=re.sub(r'</body\s*>',lambda _:footer+'</body>',s,count=1,flags=re.I)
 p.write_text(s,encoding="utf-8")
# Rewrite explicit dynamic public URLs only in JS. Keep raw/download/API URLs used by transports.
for p in root.rglob("*.js"):
 s=p.read_text(encoding="utf-8")
 s=re.sub(r'https?://(?:www\.)?ko-fi\.com/[A-Za-z0-9_.-]+',kofi,s,flags=re.I)
 s=re.sub(r'https://github\.com/(?:w2wfp/radioworks|RadioFoundry/RadioFoundry|donttellmeimcute/DM32-nxdn-p25|tylerwatt12/Open25-DM32)(?:/issues(?:/new)?|/discussions|/releases)?(?=["\x27\x60\s<])',lambda m:repo+("/issues/new" if m.group().endswith("/issues/new") else "/issues" if m.group().endswith("/issues") else "/releases" if m.group().endswith("/releases") else ""),s,flags=re.I)
 p.write_text(s,encoding="utf-8")
print("VK2FOX public links and acknowledgements applied")
