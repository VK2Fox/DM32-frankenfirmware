#!/usr/bin/env python3
"""Presentation-only overlay; preserve upstream transport, encoders and flashing logic."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
nav='<nav class="vk-nav" aria-label="VK2FOX navigation"><a href="/">Ham Hub</a><a href="/frankenfirmware/">Frankenfirmware</a><a href="/frankenfirmware/cps.html">Web CPS</a><a href="/frankenfirmware/directory/directory.html">Digital directory</a><a href="/frankenfirmware/flash.html">Firmware loader</a></nav>'
css=""" .vk-nav{display:flex;flex-wrap:wrap;gap:.5rem;padding:.75rem 1rem;margin:auto;max-width:1600px}.vk-nav a{padding:.65rem 1rem;background:#20374a;border:1px solid #52799a;border-radius:8px;color:#e8f1fa;text-decoration:none;font-weight:600}.vk-nav a:hover{background:#315b80}.vk-notice{padding:.75rem 1rem;border-left:4px solid #b58a43;margin:0 auto 1rem;max-width:1560px}.page-codeplug .wrap,.page-flash .wrap{max-width:1600px}.ed-tabs{flex-wrap:wrap}.vk-nav a:focus-visible{outline:2px solid #55d8dc} """
for name,title,notice in [
("codeplug","VK2FOX Web CPS","Compatible RadioWorks / RadioFoundry codeplug engine. Existing device limits apply. Expanded Frankenfirmware storage is not supported yet. Use Digital directory for all-mode Pi-Star lists."),
("flash","VK2FOX Firmware Loader","Existing upstream installer, backup and restore engine. No Frankenfirmware beta is available. Any upstream firmware offered is not Frankenfirmware. Back up your radio first.")]:
 p=root/name/"index.html"
 s=p.read_text(encoding="utf-8")
 if not re.search(r'id="(?:editor|flasher)"',s): raise RuntimeError("Missing engine mount")
 s=re.sub(r"<title>.*?</title>",f"<title>{title}</title>",s,count=1,flags=re.S)
 s=re.sub(r'<header class="site-header">.*?</header>',nav,s,count=1,flags=re.S)
 s=re.sub(r"<h1>.*?</h1>",f"<h1>{title}</h1>",s,count=1,flags=re.S)
 s=s.replace('<main id="main">','<main id="main"><p class="vk-notice">'+notice+'</p>',1)
 s=s.replace("</head>","<style>"+css+"</style></head>",1)
 p.write_text(s,encoding="utf-8")
 # Preserve app DOM and all script URLs; retain attribution in original footer.
print("VK2FOX presentation applied to CPS and loader")
