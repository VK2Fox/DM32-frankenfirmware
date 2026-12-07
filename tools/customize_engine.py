#!/usr/bin/env python3
"""Presentation-only overlay; preserve upstream transport, encoders and flashing logic."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
nav='<nav class="vk-nav" aria-label="VK2FOX navigation"><a href="/">Ham Hub</a><a href="/frankenfirmware/">Frankenfirmware</a><a href="/frankenfirmware/cps.html">Web CPS</a><a href="/frankenfirmware/directory/directory.html">Digital directory</a><a href="/frankenfirmware/flash.html">Firmware loader</a><a href="/frankenfirmware/radio-ui.html">Radio simulator</a><a href="/frankenfirmware/startup-image.html">Startup image</a><a href="/frankenfirmware/multimode.html">Multimode Manager</a></nav>'
css=(pathlib.Path(__file__).resolve().parents[1]/"web-suite/hamhub-theme.css").read_text(encoding="utf-8")
for name,title,notice in [
("codeplug","VK2FOX Web CPS","Compatible RadioWorks / RadioFoundry codeplug engine. Existing device limits apply. Expanded Frankenfirmware storage is not supported yet. Use Digital directory for all-mode Pi-Star lists."),
("flash","VK2FOX Firmware Loader","Select a published VK2FOX Frankenfirmware release and review its stability notes. Back up your radio first.")]:
 p=root/name/"index.html"
 s=p.read_text(encoding="utf-8")
 if not re.search(r'id="(?:editor|flasher)"',s): raise RuntimeError("Missing engine mount")
 s=re.sub(r"<title>.*?</title>",f"<title>{title}</title>",s,count=1,flags=re.S)
 header='<header class="vk-header"><div class="vk-top"><span class="vk-symbol" aria-hidden="true">📡</span><div><div class="vk-title">VK2FOX Ham Hub</div><p class="vk-sub">'+title+' · DM32 Frankenfirmware</p></div></div></header>'
 s=re.sub(r'<header class="site-header">.*?</header>',lambda m:nav+header,s,count=1,flags=re.S)
 s=re.sub(r"<h1>.*?</h1>",f"<h1>{title}</h1>",s,count=1,flags=re.S)
 s=s.replace('<main id="main">','<main id="main"><p class="vk-notice">'+notice+'</p>',1)
 s=s.replace("</main>", '<p class="vk-notice">Reporting: <a href="https://github.com/VK2Fox/DM32-frankenfirmware/issues">VK2FOX GitHub Issues</a>. Manual reports only; no automatic telemetry or backup uploads.</p></main>',1)
 credits='<section class="vk-credits" aria-label="Acknowledgements"><strong>Based on the work of other authors</strong><p>Programming and flashing engines adapted from <a href="https://github.com/w2wfp/radioworks">W2WFP RadioWorks</a> and <a href="https://github.com/RadioFoundry/RadioFoundry">the RadioFoundry authors</a>. VK2FOX provides the Ham Hub layout and Frankenfirmware integration. Original authors retain their copyright; see <a href="../UPSTREAM-LICENSE.txt">upstream MIT licence</a>.</p></section>'
 s=s.replace("</main>","</main>"+credits,1)
 s=s.replace("</head>","<style>"+css+"</style></head>",1)
 p.write_text(s,encoding="utf-8")
 # Preserve app DOM and all script URLs; retain attribution in original footer.
print("VK2FOX presentation applied to CPS and loader")
