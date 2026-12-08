#!/usr/bin/env python3
"""Build a same-origin catalogue of published VK2FOX firmware releases."""
import hashlib,json,os,pathlib,re,sys,urllib.request
REPO="VK2Fox/FrankenFox"
BASE="https://api.github.com/repos/"+REPO+"/releases"
known={
 "v0.0.10-alpha":("Experimental alpha — hardware unverified","VK2FOX modern layout replaces the default Pink style. Existing visual style values 0 and 1 are swapped; other modes and settings remain available. 1024 legacy contacts/channels."),
 "v0.0.9-alpha":("Experimental alpha — hardware unverified","Centered futuristic dark portrait layout, cyan accents, native mode controls and modern menu cards. 1024 legacy contacts/channels."),
 "v0.0.8-alpha":("Experimental alpha — hardware unverified","Futuristic VK2FOX portrait dark cards and idle RX/TX panel with native full multimode functions. 1024 legacy contacts/channels; expanded FFCT not integrated."),
 "v0.0.7-alpha":("Experimental alpha — hardware unverified","Full multimode FM/DMR/P25/NXDN/YSF/M17/D-STAR. Donor codeplug, 1024 legacy contacts and channels; expanded FFCT not integrated. Matching CPS required for new modes."),
 "v0.0.6-alpha":("Experimental alpha — hardware unverified","Future-style dark home and list cards, Frankenfox default startup logo, native RadioFoundry settings and mapped DMR contacts."),
 "v0.0.5-alpha":("Experimental alpha — hardware unverified","VK2FOX dark theme and startup wordmark with original RadioFoundry settings and mapped DMR contacts. Engineering serial transfer only."),
 "v0.0.4-alpha":("Experimental alpha — hardware unverified","Maps native DMR contacts into the main radio Contacts list, up to 20,000 slots when initialized. Serial engineering transfer only; P25/NXDN storage not selectable."),
 "v0.0.3-alpha":("Experimental alpha — hardware unverified","Adds an engineering serial transfer protocol for slots 1,025–20,000. Main radio contact menus and normal CPS Write Radio remain limited to 1,024. Use at own risk."),
 "v0.0.1-alpha":("Experimental alpha — hardware unverified","Initial scalable channel-bank tracking. Original 1,024 contacts and channels; no expanded storage transfer."),
 "v0.0.2-alpha.1":("Experimental alpha — hardware unverified","Adds VK2FOX About identification and read-only contact extension header diagnostic. Still 1,024 contacts; expanded transfers are not enabled.")
}
def fetch(url,limit):
 headers={"User-Agent":"FrankenFox-release-builder","Accept":"application/json" if url.startswith("https://api.github.com/") else "application/octet-stream"}
 if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
  headers["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
 req=urllib.request.Request(url,headers=headers)
 with urllib.request.urlopen(req,timeout=60) as r: data=r.read(limit+1)
 if len(data)>limit:raise ValueError("Oversized download")
 return data
def build(out):
 out.mkdir(parents=True,exist_ok=True)
 rows=[]
 for page in range(1,101):
  releases=json.loads(fetch(BASE+"?per_page=100&page="+str(page),8*1024*1024))
  if not isinstance(releases,list):raise RuntimeError("Invalid GitHub release response")
  for rel in releases:
   if rel.get("draft"):continue
   tag=rel["tag_name"]
   stability,description=known.get(tag,("Prerelease — hardware validation not established" if rel.get("prerelease") else "Published release — stability not independently verified",(rel.get("body") or "See release notes.").strip().split("\n")[0][:350]))
   row={"tag":tag,"stability":stability,"description":description,"url":rel["html_url"],"published":rel.get("published_at"),"installable":False}
   rows.append(row)
   if not re.fullmatch(r"v[0-9A-Za-z.\-]+",tag):continue
   name="dm32-frankenfirmware-"+tag+".bin"
   assets={a["name"]:a for a in rel.get("assets",[])}
   if "FrankenFox-DM32-"+tag+".bin" in assets:name="FrankenFox-DM32-"+tag+".bin"
   if name not in assets or "manifest.json" not in assets:continue
   try:
    def asset(n,limit):
     a=assets[n];url="https://github.com/"+REPO+"/releases/download/"+tag+"/"+n
     data=fetch(url,limit)
     digest=a.get("digest","")
     if len(data)!=a["size"] or digest!="sha256:"+hashlib.sha256(data).hexdigest():raise ValueError("Asset digest mismatch")
     return data
    m=json.loads(asset("manifest.json",65536))
    if m.get("board")!="dm32" or m.get("version")!=tag or m.get("application_base")!="0x0300C000" or m.get("codec_slot")!="0x030E8000" or m.get("codec_included") is not False:raise ValueError("Incompatible manifest")
    data=asset(name,901120)
    digest=hashlib.sha256(data).hexdigest()
    if not data or len(data)!=m["bytes"] or digest!=m["sha256"] or not re.fullmatch("[a-f0-9]{40}",m["source_commit"]):raise ValueError("Firmware verification failed")
    (out/name).write_bytes(data)
    row.update(installable=True,file=name,bytes=len(data),sha256=digest,source_commit=m["source_commit"],contacts=m.get("contacts","unknown"))
   except Exception as e:print("Release listed but installation disabled:",tag,e)
  if len(releases)<100:break
 else:raise RuntimeError("Release pagination limit reached")
 rows.sort(key=lambda r:r.get("published") or "",reverse=True)
 if not any(r["installable"] for r in rows):raise RuntimeError("No verified DM32 firmware releases")
 (out/"releases.json").write_text(json.dumps({"releases":rows},indent=2))
 print("Release catalogue:",len(rows),"published,",sum(r["installable"] for r in rows),"verified images")
if __name__=="__main__":build(pathlib.Path(sys.argv[1]))
