#!/usr/bin/env python3
"""Build a relocatable VK2FOX web suite from pinned RadioWorks v1.3.0."""
import argparse, pathlib, shutil, subprocess, sys, json, zipfile, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
PIN="96b30a7ae0f38becede05a7c49ab7b006d2ed082"
def run(*args,**kw): return subprocess.run(args,check=True,**kw)
def build(out):
    out=out.resolve()
    if out.exists(): raise SystemExit("Output already exists; choose a new path")
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        staged=pathlib.Path(tmp)/"frankenfirmware"
        staged.mkdir()
        src=ROOT/"upstream/radioworks-web"
        actual=subprocess.check_output(["git","-C",str(src),"rev-parse","HEAD"],text=True).strip()
        if actual!=PIN: raise RuntimeError("RadioWorks engine pin mismatch")
        engine=staged/"engine"
        # Apply JS overlays before upstream stamps all module URLs. Restore source afterwards.
        editor=src/"site/static/js/editor/app.js"
        flasher=src/"site/static/js/flasher/app.js"
        importer=editor.parent/"pistar-vk2fox.js"
        original_editor=editor.read_bytes()
        original_flasher=flasher.read_bytes()
        if importer.exists(): raise RuntimeError("Unexpected existing Pi-Star overlay")
        try:
            run(sys.executable,str(ROOT/"tools/pin_loader.py"),str(src/"site"))
            run(sys.executable,str(ROOT/"tools/install_pistar_import.py"),str(src/"site"))
            run(sys.executable,str(src/"site/build.py"),"--out",str(engine),"--repo-url","https://github.com/w2wfp/radioworks","--ref","v1.3.0",cwd=src)
        finally:
            editor.write_bytes(original_editor)
            flasher.write_bytes(original_flasher)
            importer.unlink(missing_ok=True)
            (editor.parent/"pistar-library.js").unlink(missing_ok=True)
        shutil.copy2(src/"LICENSE",engine/"UPSTREAM-LICENSE.txt")
        run(sys.executable,str(ROOT/"tools/customize_engine.py"),str(engine))
        assert "Auto import Pi-Star TGs" in (engine/"static/js/editor/app.js").read_text()
        assert "pistar-vk2fox.js?v=" in (engine/"static/js/editor/app.js").read_text()
        assert (engine/"static/js/editor/pistar-vk2fox.js").is_file()
        assert (engine/"static/js/editor/pistar-library.js").is_file()
        assert "Pi-Star Library" in (engine/"static/js/editor/app.js").read_text()
        import urllib.request, hashlib
        release_dir=engine/"firmware"
        release_dir.mkdir(exist_ok=True)
        name="dm32-frankenfirmware-v0.0.1-alpha.bin"
        url="https://github.com/VK2Fox/DM32-frankenfirmware/releases/download/v0.0.1-alpha/"+name
        with urllib.request.urlopen(url,timeout=60) as response:
            data=response.read(901121)
        if len(data)!=779904 or hashlib.sha256(data).hexdigest()!="256882eafb1874c79716cb4a20c2ad74272f713d9f9da3df4ecdc1f8354d8c12":
            raise RuntimeError("Pinned alpha image verification failed")
        (release_dir/name).write_bytes(data)
        shutil.copytree(ROOT/"web-cps",staged/"directory",ignore=shutil.ignore_patterns("README.md","cps.html","cps.js"))
        shutil.copy2(ROOT/"web-suite/index.html",staged/"index.html")
        shutil.copy2(ROOT/"web-suite/style.css",staged/"style.css")
        shutil.copy2(ROOT/"web-flasher/index.html",staged/"flash.html")
        for name in ("cps.html","cps.js"):
            shutil.copy2(ROOT/"web-cps"/name,staged/name)
        shutil.copy2(ROOT/"web-flasher/loader.js",staged/"loader.js")
        shutil.copy2(ROOT/"web-suite/hamhub-theme.css",staged/"hamhub-theme.css")
        (staged/"engine-info.json").write_text(json.dumps({"engine":"RadioWorks v1.3.0 with VK2FOX interface","frankenfirmware_write_supported":False,"firmware_release_included":False},indent=2))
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
