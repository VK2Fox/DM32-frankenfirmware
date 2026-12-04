#!/usr/bin/env python3
"""Build a relocatable VK2FOX web suite from pinned RadioWorks v1.3.0."""
import argparse, pathlib, shutil, subprocess, sys, json, zipfile, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
PIN="96b30a7ae0f38becede05a7c49ab7b006d2ed082"
def run(*args,**kw): return subprocess.run(args,check=True,**kw)
def build(out):
    src=ROOT/"upstream/radioworks-web"
    rev=subprocess.check_output(["git","-C",str(src),"rev-parse","HEAD"],text=True).strip()
    if rev!=PIN: raise SystemExit("Wrong RadioWorks web source revision; run git submodule update --init upstream/radioworks-web")
    out=out.resolve()
    if out.exists(): raise SystemExit("Output already exists; choose a new path")
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        staged=pathlib.Path(tmp)/"frankenfirmware"
        engine=staged/"engine"
        run(sys.executable,str(src/"site/build.py"),"--out",str(engine),"--repo-url","https://github.com/w2wfp/radioworks","--ref","v1.3.0",cwd=src)
        for name in ("codeplug","flash"):
            if not (engine/name/"index.html").is_file(): raise RuntimeError("Missing upstream "+name)
        # Preserve original engine and notices; expose legacy tools as such.
        shutil.copy2(src/"LICENSE",engine/"UPSTREAM-LICENSE.txt")
        shutil.copytree(ROOT/"web-cps",staged/"directory",ignore=shutil.ignore_patterns("README.md"))
        shutil.copy2(ROOT/"web-suite/index.html",staged/"index.html")
        shutil.copy2(ROOT/"web-suite/style.css",staged/"style.css")
        shutil.copy2(ROOT/"web-flasher/index.html",staged/"flash.html")
        (staged/"engine-info.json").write_text(json.dumps({"engine":"RadioWorks v1.3.0","commit":PIN,"frankenfirmware_write_supported":False,"firmware_release_included":False},indent=2))
        # No experimental release images or private dumps are staged.
        for p in staged.rglob("*"):
            if p.is_file() and p.stat().st_size>25*1024*1024: raise RuntimeError("Cloudflare asset too large: "+str(p))
        staged.rename(out)
    print("Built",out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=pathlib.Path,default=ROOT/"build/web/frankenfirmware")
    p.add_argument("--zip",type=pathlib.Path)
    a=p.parse_args();build(a.out)
    if a.zip:
        a.zip.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(a.zip,"x",zipfile.ZIP_DEFLATED) as z:
            for f in sorted(a.out.rglob("*")):
                if f.is_file(): z.write(f,"frankenfirmware/"+f.relative_to(a.out).as_posix())
if __name__=="__main__": main()
