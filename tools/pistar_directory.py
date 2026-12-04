#!/usr/bin/env python3
"""Fetch public Pi-Star directories for personal offline CPS use. No radio writes."""
import argparse, csv, json, re, urllib.request, pathlib, tempfile, os
from html.parser import HTMLParser
BASE="https://www.pistar.uk/"
SOURCES=[
 ("DMR","BrandMeister","downloads/TGList_BM.txt","bm"),
 ("DMR","DMR+","dmr_dmr%2B_talkgroups.php","html"),
 ("DMR","TGIF","dmr_tgif_talkgroups.php","html"),
 ("DMR","FreeDMR","dmr_freedmr_talkgroups.php","html"),
 ("DMR","System X","dmr_systemx_talkgroups.php","html"),
 ("DMR","DVSPh","dmr_dvsph_talkgroups.php","html"),
 ("P25","Pi-Star","downloads/TGList_P25.txt","tg"),
 ("NXDN","Pi-Star","downloads/TGList_NXDN.txt","tg"),
 ("YSF","YSF","downloads/YSF_Hosts.txt","room"),
 ("YSF","FCS","downloads/FCS_Hosts.txt","room"),
 ("DSTAR","REF","downloads/DPlus_Hosts.txt","ref"),
 ("DSTAR","XRF","downloads/DExtra_Hosts.txt","ref"),
 ("DSTAR","DCS","downloads/DCS_Hosts.txt","ref"),
 ("DSTAR","XLX","downloads/XLXHosts.txt","xlx"),
 ("M17","M17","downloads/M17_Hosts.txt","ref")]
FIELDS=("protocol","network","kind","address","name","description","module","source","hidden","favorite")
class Table(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows=[]; self.row=None; self.cell=None
    def handle_starttag(self,tag,attrs):
        if tag=="tr": self.row=[]
        if tag=="td" and self.row is not None: self.cell=[]
    def handle_data(self,data):
        if self.cell is not None: self.cell.append(data)
    def handle_endtag(self,tag):
        if tag=="td" and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split())); self.cell=None
        if tag=="tr" and self.row is not None:
            self.rows.append(self.row); self.row=None; self.cell=None
def parse(spec,body):
    mode,net,path,fmt=spec
    if fmt=="html":
        t=Table(); t.feed(body); rows=t.rows
    else:
        rows=[line.strip().split() if fmt=="ref" else next(csv.reader([line],delimiter=";")) for line in body.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    out=[]
    for row in rows:
        row=[v.strip() for v in row]
        if not row: continue
        a=row[0]; kind="talkgroup"; desc=""
        if fmt=="html":
            match=re.fullmatch(r"TG\s*(\d+)",a,re.I)
            if not match or len(row)<2: continue
            a=match[1]; name=row[1]; desc=" ".join(row[2:])
        elif fmt=="bm":
            if len(row)<4 or row[1]!="0": continue
            name,desc=row[2:4]
        elif fmt=="tg":
            if len(row)<3: continue
            name,desc=row[1:3]
        elif fmt=="room":
            if len(row)<3: continue
            kind="room"; name,desc=row[1:3]
            if not re.fullmatch(r"\d{5}" if net=="YSF" else r"FCS\d{5}",a): continue
        else:
            kind="reflector"
            if fmt=="xlx": a="XLX"+a
            if not re.fullmatch(r"(?:REF|XRF|DCS|XLX)[A-Z0-9]{3}" if mode=="DSTAR" else r"M17-[A-Z0-9]{3}",a): continue
            name=a
        if kind=="talkgroup":
            if not a.isdecimal(): continue
            n=int(a); limit=16777215 if mode=="DMR" else 65535
            if not 0<n<=limit: continue
            a=str(n)
            if mode in ("P25","NXDN") and n in (10,9999): kind="gateway_command"
        out.append(dict(zip(FIELDS,(mode,net,kind,a,name or a,desc,"",BASE+path,"0","0"))))
    if not out: raise ValueError("No recognized entries")
    return out
def key(r): return tuple(r.get(k,"") for k in ("protocol","network","kind","address","module"))
def merge(defaults,custom):
    result={key(r):r.copy() for r in defaults}
    for r in custom:
        k=key(r)
        if not all(k[:4]): raise ValueError("Custom entry missing identity")
        if r.get("hidden")=="1": result.pop(k,None); continue
        base=result.get(k,{f:"" for f in FIELDS}).copy()
        base.update({f:v for f,v in r.items() if f in FIELDS and v!=""})
        base["source"]="custom"; result[k]=base
    return sorted(result.values(),key=key)
def write_csv(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",newline="",dir=path.parent,delete=False) as f:
        tmp=f.name; w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    os.replace(tmp,path)
def read_csv(path):
    if not path.exists(): return []
    with path.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=pathlib.Path,default=pathlib.Path("directory-local"))
    p.add_argument("--custom",type=pathlib.Path,default=pathlib.Path("directory-local/custom.csv"))
    a=p.parse_args(); defaults=[]; report=[]
    for spec in SOURCES:
        mode,net,path,fmt=spec
        cache=a.output/"cache"/(mode+"-"+re.sub(r"[^a-zA-Z0-9]","_",net)+".csv")
        try:
            req=urllib.request.Request(BASE+path,headers={"User-Agent":"DM32-Frankenfirmware directory importer"})
            with urllib.request.urlopen(req,timeout=25) as r:
                raw=r.read(8_000_001)
            if len(raw)>8_000_000: raise ValueError("Response too large")
            rows=parse(spec,raw.decode("utf-8-sig"))
            write_csv(cache,rows); state="fresh"
        except Exception as e:
            rows=read_csv(cache); state="cached" if rows else "unavailable"
            print(net,state,str(e))
        defaults.extend(rows); report.append({"protocol":mode,"network":net,"status":state,"rows":len(rows)})
    write_csv(a.output/"defaults.csv",merge(defaults,[]))
    write_csv(a.output/"directory.csv",merge(defaults,read_csv(a.custom)))
    (a.output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
    if any(r["status"]=="unavailable" for r in report): raise SystemExit(2)
if __name__=="__main__": main()
